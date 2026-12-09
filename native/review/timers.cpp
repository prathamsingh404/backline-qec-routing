// Measurement-only entry points. The active process loads the matching Catalyst runtime first.
#include "TransportCAPI.h"
#include "TransportABI.h"
#include <bit>
#include <chrono>
#include <cstdint>

using Clock = std::chrono::steady_clock;
static int64_t ns(Clock::duration d) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(d).count();
}

extern "C" int session_round(CatalystTransportSession *ctrl, const void *payload, size_t bytes,
                             uint32_t role, void *reply, size_t capacity) {
    if (__catalyst__transport__stage_payload(ctrl, payload, bytes, role) ||
        __catalyst__transport__post(ctrl, 0)) return -1;
    return __catalyst__transport__collect(ctrl, reply, capacity);
}

// mode 0/1 are static, mode 2 gates a weight-based preference using selected-role EWMA.
// Inputs are packed for every mode. Labels and reference outputs stay in the caller.
extern "C" int native_round(CatalystCoprocessorFn decode, void *ctx, const uint8_t *payload,
                            size_t bytes, unsigned mode, int64_t budget, double *estimates,
                            uint8_t *reply, int64_t *intervals) {
    const auto start = Clock::now();
    unsigned weight = 0;
    if (mode==2) {
        for (size_t i=0; i<bytes; ++i) weight += std::popcount(payload[i]);
    }
    const auto featured = Clock::now();
    unsigned role = mode;
    if (mode==2) {
        role = weight >= 10;
        const auto remaining = budget - ns(featured-start);
        if (estimates[role] > remaining) {
            if (estimates[1-role] <= remaining) role = 1-role;
            else role = estimates[1] < estimates[0];
        }
    }
    const auto decided = Clock::now();
    const auto result = decode(payload,bytes,role,reply,2,ctx);
    const auto decoded = Clock::now();
    if (mode==2) estimates[role] += .1 * (ns(decoded-decided)-estimates[role]);
    const auto end = Clock::now();
    intervals[0] = ns(featured-start);
    intervals[1] = ns(decided-featured);
    intervals[2] = ns(decoded-decided);
    intervals[3] = ns(end-decoded);
    return (result==2 && reply[1]==role) ? 0 : -1;
}
