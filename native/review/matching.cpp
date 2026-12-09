// CPU callback for the six-argument Catalyst API. Each session owns its matching graphs.
#include "TransportABI.h"
#include "ConfigParser.hpp"
#include "pymatching/sparse_blossom/driver/user_graph.h"
#include "pymatching/sparse_blossom/driver/mwpm_decoding.h"
#include <bit>
#include <chrono>
#include <fstream>
#include <iterator>
#include <memory>
#include <mutex>
#include <vector>

namespace {
using namespace catalyst::transport::common;
struct Model {
    size_t detectors;
    pm::Mwpm ordinary, correlated;
    std::mutex lock;
    explicit Model(const stim::DetectorErrorModel &dem)
        : detectors(dem.count_detectors()),
          ordinary(pm::detector_error_model_to_mwpm(dem, pm::NUM_DISTINCT_WEIGHTS)),
          correlated(pm::detector_error_model_to_mwpm(dem, pm::NUM_DISTINCT_WEIGHTS, true, true)) {}
};
void *init(const char *config) noexcept {
    try {
        if (!config) return nullptr;
        auto path = configparser::find(config,"model");
        if (!path) return nullptr;
        std::ifstream stream{std::string(*path)};
        if (!stream) return nullptr;
        std::string text{std::istreambuf_iterator<char>(stream), {}};
        stim::DetectorErrorModel dem(text.c_str());
        size_t bytes = (dem.count_detectors()+7)/8;
        if (!bytes || dem.count_observables()!=1) return nullptr;
        auto in = configparser::find(config,"in_bytes");
        auto out = configparser::find(config,"out_bytes");
        if ((in && *in != std::to_string(bytes)) || (out && *out != "2")) return nullptr;
        return new Model(dem);
    } catch (...) { return nullptr; }
}
void fini(void *ctx) { delete static_cast<Model *>(ctx); }
}

extern "C" const CatalystCoprocessorFnInfo *matching_b2_info() {
    static const CatalystCoprocessorFnInfo info{2,0,init,fini};
    return &info;
}

extern "C" size_t matching_b2(const void *input, size_t length, uint32_t role, void *output,
                              size_t capacity, void *ctx) noexcept {
    if (!ctx || !input || !output || capacity<2 || role>1) return SIZE_MAX;
    try {
        auto &model = *static_cast<Model *>(ctx);
        size_t bytes = (model.detectors+7)/8;
        // BL16 delivers eight zero-padded bytes. BLV preserves the staged length.
        if (length!=bytes && !(bytes<8 && length==8)) return SIZE_MAX;
        auto *data = static_cast<const uint8_t *>(input);
        std::vector<uint64_t> hits;
        for (size_t i=0; i<length; ++i) {
            unsigned bits = data[i];
            while (bits) {
                size_t detector = 8*i + std::countr_zero(bits);
                if (detector>=model.detectors) return SIZE_MAX;
                hits.push_back(detector);
                bits &= bits-1;
            }
        }
        std::lock_guard guard(model.lock);
        auto &graph = role ? model.correlated : model.ordinary;
        auto result = pm::decode_detection_events_for_up_to_64_observables(graph,hits,role==1);
        auto *reply = static_cast<uint8_t *>(output);
        reply[0] = result.obs_mask;
        reply[1] = role;
        return 2;
    } catch (...) { return SIZE_MAX; }
}
static_assert(std::is_convertible_v<decltype(&matching_b2), CatalystCoprocessorFn>);
