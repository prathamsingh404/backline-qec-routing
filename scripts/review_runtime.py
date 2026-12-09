"""Run matched CPU paths on known inputs. Use separate processes for incompatible ABIs."""
import argparse
from contextlib import ExitStack, contextmanager
import csv
import ctypes as ct
import gzip
import hashlib
import json
import os
from pathlib import Path
import random
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import numpy as np

from qec_routing.config import Case
from qec_routing.experiment import command, derive_seed, environment, generate
from qec_routing.workloads import prepare, sample, surface_circuit

P, N, U, S = ct.c_void_p, ct.c_size_t, ct.c_uint32, ct.c_char_p


def bind(lib, name, result, *args):
    f = getattr(lib, name)
    f.argtypes, f.restype = list(args), result
    return f


class Info(ct.Structure):
    _fields_ = [("version", U), ("reserved", U), ("init", ct.CFUNCTYPE(P,S)),
                ("fini", ct.CFUNCTYPE(None,P))]


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


class Runtime:
    def __init__(self, args):
        self.legacy = args.mode == "legacy"
        self.directory = args.runtime.resolve()
        self.rt = ct.CDLL(str(self.directory/"librt_transport.so"), mode=ct.RTLD_GLOBAL)
        self.adapter = ct.CDLL(str(args.adapter.resolve()), mode=ct.RTLD_GLOBAL)
        self.timers = ct.CDLL(str(args.timers.resolve()))
        self.round = bind(self.timers, "session_round", ct.c_int, P,P,N,U,P,N)
        self.native = bind(self.timers, "native_round", ct.c_int, P,P,P,N,U,ct.c_int64,P,P,P)
        if self.legacy:
            self.callback = bind(self.adapter,"matching_coprocessor",N,P,N,P,N,P)
        else:
            self.callback = bind(self.adapter,"matching_b2",N,P,N,U,P,N,P)

    @contextmanager
    def model(self, dem, filename):
        if self.legacy:
            prepare_fn = bind(self.adapter,"matching_prepare",ct.c_int,S)
            require(prepare_fn(str(dem).encode()) == 0, "legacy graph preparation")
            try:
                yield None
            finally:
                bind(self.adapter,"matching_release",None)()
        else:
            filename.write_text(str(dem))
            info = bind(self.adapter,"matching_b2_info",ct.POINTER(Info))().contents
            require(info.version == 2, "unexpected callback ABI")
            ctx = info.init(f"model={filename}".encode())
            require(ctx, "current graph preparation")
            try:
                yield ctx
            finally:
                info.fini(ctx)

    @contextmanager
    def session(self, size, filename, variable):
        def api(name, ret, *args):
            return bind(self.rt, "__catalyst__transport__"+name, ret, *args)

        config = "" if self.legacy else (
            f"frame={'blv' if variable else 'bl16'};frame_payload={size};fn.model={filename};"
            f"fn.in_bytes={size};fn.out_bytes=2")
        with ExitStack() as cleanup:
            sessions = []
            for role, side in enumerate(("controller","coprocessor")):
                path = self.directory/f"libcatalyst_transport_memcpy_{side}.so"
                session = api("create",P,S,S,ct.c_int,S)(os.fsencode(path),config.encode(),role,b"qec-review")
                require(session, "create session")
                cleanup.callback(api("destroy",None,P),session)
                sessions.append(session)
            ctrl,cop = sessions
            for s in sessions:
                require(api("connect",ct.c_int,P,S,ct.c_uint16)(s,b"loopback",19008)==0,"connect")
            for s in sessions:
                require(api("exchange_keys",ct.c_int,P)(s)==0,"exchange keys")
            for s in sessions:
                require(api("establish_channel",ct.c_int,P,S)(s,b"memcpy")==0,"establish channel")
            capacity = 8 if self.legacy else 2
            require(api("set_message_sizes",ct.c_int,P,U,ct.c_uint64,ct.c_uint64)(
                ctrl,0,size,capacity)==0, "message sizes")
            require(api("set_coprocessor_fn",ct.c_int,P,S)(cop,self.callback.__name__.encode())==0,
                    "bind callback")
            for s in sessions:
                api("start",None,P)(s)
                cleanup.callback(api("stop",None,P),s)
            yield ctrl


def packed(syndrome, legacy):
    data = np.packbits(syndrome,bitorder="little").tobytes()
    return data.ljust(8,b"\0") if legacy else data


def runtime_trial(args, rt, case, ctx, model_path, stream):
    inputs, labels, _ = generate(case,args.shots,args.seed)
    pair = prepare(case)
    payloads = [packed(s,rt.legacy) for s in inputs]
    size = len(payloads[0])
    reply = (ct.c_uint8*8)()
    paths = ["direct","persistent"]
    if rt.legacy:
        from qec_routing.backline_cpu import compiled_decode
        compiled = compiled_decode(args.adapter.resolve())
        paths.append("qnode")
    # Warm all paths on a separate input. Rotate path order by block. Sessions span
    # all shots in their block; close them before a QNode creates its own session.
    warm, _ = sample(case,1,case.prior,derive_seed(args.seed,10))
    warm_data = packed(warm[0],rt.legacy)
    for block,start in enumerate(range(0,len(inputs),32)):
        offset = block % len(paths)
        for path in paths[offset:]+paths[:offset]:
            with ExitStack() as stack:
                if path=="persistent":
                    ctrl = stack.enter_context(rt.session(size,model_path,case.distance>3))
                def call(data, role):
                    if path=="qnode":
                        return compiled(np.frombuffer(data,dtype=np.uint8),role)
                    if path=="persistent":
                        rc = rt.round(ctrl,data,size,role,reply,8 if rt.legacy else 2)
                        require(rc==0,"transport")
                    elif rt.legacy:
                        frame = data + role.to_bytes(4,"little") + bytes(4)
                        require(rt.callback(frame,len(frame),reply,8,None)==2,"legacy callback")
                    else:
                        require(rt.callback(data,size,role,reply,2,ctx)==2,"current callback")
                    require(reply[1]==role,"role echo")
                    return reply[0]
                for role in (0,1):
                    require(call(warm_data,role)==pair.decode[role](warm[0]),"warmup reply")
                for i in range(start,min(start+32,len(inputs))):
                    role = i%2
                    t = perf_counter_ns()
                    prediction = call(payloads[i],role)
                    elapsed = perf_counter_ns()-t
                    require(prediction==pair.decode[role](inputs[i]),"logical prediction")
                    stream.writerow((args.seed,case.distance,path,i,role,prediction,labels[i],elapsed))
    return dict(input_sha256=hashlib.sha256(np.asarray(inputs,dtype=np.uint8).tobytes()
                                         +bytes(labels)).hexdigest(),
                packed_bytes=size,detectors=len(inputs[0]))


def native_trial(args, rt, case, ctx, writer):
    roles = ("static_fast","static_strong","native_deadline")
    reply = (ct.c_uint8*2)()
    times = (ct.c_int64*4)()
    dummy = (ct.c_double*2)()
    meta = {}
    ref = prepare(case)
    for seed in (1429,args.seed):
        warm, _ = sample(case,512,case.prior,derive_seed(seed,10))
        costs = [[],[]]
        for i,syndrome in enumerate(warm):
            data = packed(syndrome,False)
            for role in (i%2,1-i%2):
                require(rt.native(rt.callback,ctx,data,len(data),role,0,dummy,reply,times)==0,"warmup")
                costs[role].append(times[2])
        estimates = [float(np.median(x)) for x in costs]
        inputs,labels,_ = generate(case,args.shots,seed)
        payloads = [packed(s,False) for s in inputs]
        expected = [[int(f(s)) for s in inputs] for f in ref.decode]
        meta[seed] = dict(medians=estimates, input_sha256=hashlib.sha256(
            np.asarray(inputs,dtype=np.uint8).tobytes()+bytes(labels)).hexdigest())
        for budget in (6000,15000):
            state = (ct.c_double*2)(*estimates)
            order = [0,1,2]
            random.Random(derive_seed(seed,30,budget)).shuffle(order)
            for block,start in enumerate(range(0,len(inputs),64)):
                offset = block%3
                for mode in order[offset:]+order[:offset]:
                    for i in range(start,min(len(inputs),start+64)):
                        data = payloads[i]
                        require(rt.native(rt.callback,ctx,data,len(data),mode,budget,state,reply,times)==0,
                                "native callback")
                        prediction,role = reply
                        require(prediction==expected[role][i],"native reference")
                        writer.writerow((seed,budget,roles[mode],i,role,prediction,labels[i],*times))


    return meta


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode",choices=("legacy","current","native"),required=True)
    for name in ("adapter","runtime","timers","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--seed",type=int,default=1481)
    parser.add_argument("--shots",type=int,default=512)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    meta = dict(mode=args.mode,seed=args.seed,shots=args.shots,environment=environment(),
                git=command(["git","rev-parse","HEAD"]), status="running",
                adapter_sha256=hashlib.sha256(args.adapter.read_bytes()).hexdigest(),cells={})
    manifest=args.out/"metadata.json"
    manifest.write_text(json.dumps(meta,indent=2))
    rt = Runtime(args)
    with TemporaryDirectory() as tmp, gzip.open(args.out/"shots.csv.gz","wt",newline="") as stream:
        writer = csv.writer(stream)
        if args.mode=="native":
            writer.writerow("seed budget_ns policy shot role prediction actual feature_ns decision_ns decode_ns update_ns".split())
            distances = (5,)
        else:
            writer.writerow("seed distance path shot role prediction actual ns".split())
            distances = (3,) if rt.legacy else (3,5,7)
        for d in distances:
            case=Case("review","surface",(.008,),.008,d,d,"z",threshold=10)
            dem=surface_circuit(d,d,"z",.008).detector_error_model(decompose_errors=True)
            filename=Path(tmp)/"model.dem"
            with rt.model(dem,filename) as ctx:
                if args.mode=="native":
                    meta["cells"][d]=native_trial(args,rt,case,ctx,writer)
                else:
                    meta["cells"][d]=runtime_trial(args,rt,case,ctx,filename,writer)
    meta["status"]="complete"
    manifest.write_text(json.dumps(meta,indent=2)+"\n")


if __name__=="__main__":
    main()
