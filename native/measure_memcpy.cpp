// Measure the public Catalyst 0.16.0b1 transport calls with persistent sessions.
#include "TransportCAPI.h"
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
#include <dlfcn.h>

using Clock = std::chrono::steady_clock;
using Session = std::unique_ptr<CatalystTransportSession, decltype(&__catalyst__transport__destroy)>;

static void check(int status) {
    if (status != 0) throw std::runtime_error("transport operation failed");
}

static long long ns(Clock::duration time) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(time).count();
}

int main(int argc, char **argv) try {
    if (argc != 2) throw std::invalid_argument("expected the Catalyst lib directory");
    const std::string lib = std::string(argv[1]) + "/";
    if (!dlopen((lib+"libsteane_coprocessor_cpu.so").c_str(), RTLD_NOW|RTLD_GLOBAL))
        throw std::runtime_error(dlerror());
    auto create = [&](const std::string &side, int role) {
        const auto path = lib+"libcatalyst_transport_memcpy_"+side+".so";
        Session s(__catalyst__transport__create(path.c_str(),"",role,"qec-measure"),
                  __catalyst__transport__destroy);
        if (!s) throw std::runtime_error("session creation failed");
        return s;
    };
    auto ctrl = create("controller",0);
    auto cop = create("coprocessor",1);
    for (auto *s : {ctrl.get(),cop.get()}) check(__catalyst__transport__connect(s,"loopback",19003));
    for (auto *s : {ctrl.get(),cop.get()}) check(__catalyst__transport__exchange_keys(s));
    for (auto *s : {ctrl.get(),cop.get()}) check(__catalyst__transport__establish_channel(s,"memcpy"));
    check(__catalyst__transport__set_message_sizes(ctrl.get(),0,8,8));
    check(__catalyst__transport__set_coprocessor_fn(cop.get(),"steane_coprocessor"));
    __catalyst__transport__start(ctrl.get());
    __catalyst__transport__start(cop.get());
    constexpr std::array<int,8> expected = {-1,6,4,5,0,3,1,2};
    std::vector<std::array<long long,4>> trace;
    trace.reserve(10000);
    for (int i = 0; i < 10256; ++i) {
        auto s = static_cast<unsigned>(i%8);
        std::uint8_t request[8] = {static_cast<uint8_t>(s>>2), static_cast<uint8_t>((s>>1)&1),
                                   static_cast<uint8_t>(s&1)};
        int64_t reply = -2;
        auto a = Clock::now();
        check(__catalyst__transport__stage_payload(ctrl.get(),request,8,0));
        auto b = Clock::now();
        check(__catalyst__transport__post(ctrl.get(),0));
        auto c = Clock::now();
        check(__catalyst__transport__collect(ctrl.get(),&reply,8));
        auto d = Clock::now();
        if (reply != expected[s]) throw std::runtime_error("incorrect Steane reply");
        if (i>=256) trace.push_back({ns(b-a),ns(c-b),ns(d-c),ns(d-a)});
    }
    __catalyst__transport__stop(ctrl.get());
    __catalyst__transport__stop(cop.get());
    std::cout << "stage_ns,post_ns,collect_ns,total_ns\n";
    for (auto row : trace)
        std::cout << row[0] << ',' << row[1] << ',' << row[2] << ',' << row[3] << '\n';
} catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
}
