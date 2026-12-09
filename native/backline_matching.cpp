// Catalyst v0.16.0b1 memcpy responder. A request carries 64 detector bits
// followed by a uint32 decoder ID. The runtime owns both frame buffers.
#include <cstdint>
#include <cstring>
#include <memory>
#include <mutex>
#include <vector>
#include "pymatching/sparse_blossom/driver/mwpm_decoding.h"
#include "pymatching/sparse_blossom/driver/user_graph.h"

namespace {
struct Model {
    size_t detectors;
    pm::Mwpm plain;
    pm::Mwpm correlated;
    explicit Model(const stim::DetectorErrorModel &dem)
        : detectors(dem.count_detectors()),
          plain(pm::detector_error_model_to_mwpm(dem, pm::NUM_DISTINCT_WEIGHTS)),
          correlated(pm::detector_error_model_to_mwpm(dem, pm::NUM_DISTINCT_WEIGHTS, true, true)) {}
};
std::unique_ptr<Model> model;
std::mutex lock;
}

// One active model per loaded library. Configuration and teardown are serialized
// with decode; callers finish all shots before switching to a different model.
extern "C" int matching_prepare(const char *dem_text) noexcept {
    if (!dem_text) return 1;
    try {
        stim::DetectorErrorModel dem(dem_text);
        if (dem.count_detectors() > 64 || dem.count_observables() != 1) return 1;
        auto next = std::make_unique<Model>(dem);
        std::lock_guard guard(lock);
        model.swap(next);
        return 0;
    } catch (...) { return 1; }
}

extern "C" void matching_release() noexcept {
    std::lock_guard guard(lock);
    model.reset();
}

extern "C" size_t matching_coprocessor(const void *input, size_t length, void *output,
                                      size_t capacity, void *) noexcept {
    if (!output || capacity < 2) return 0;
    auto *reply = static_cast<uint8_t *>(output);
    reply[0] = reply[1] = 255;  // Checked by host even on fixed-length transports.
    if (!input || length < 12) return 2;
    uint64_t bits;
    uint32_t id;
    std::memcpy(&bits, input, 8);
    std::memcpy(&id, static_cast<const uint8_t *>(input) + 8, 4);
    try {
        std::lock_guard guard(lock);
        if (!model || id > 1 || (model->detectors < 64 && bits >> model->detectors)) return 2;
        std::vector<uint64_t> hits;
        while (bits) {
            hits.push_back(__builtin_ctzll(bits));
            bits &= bits - 1;
        }
        auto &graph = id ? model->correlated : model->plain;
        auto result = pm::decode_detection_events_for_up_to_64_observables(graph, hits, id == 1);
        reply[0] = static_cast<uint8_t>(result.obs_mask);
        reply[1] = static_cast<uint8_t>(id);
    } catch (...) { return 2; }
    return 2;
}
