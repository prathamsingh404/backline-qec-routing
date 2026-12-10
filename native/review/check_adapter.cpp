#include "TransportABI.h"
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <string>

extern "C" const CatalystCoprocessorFnInfo *matching_b2_info();
extern "C" size_t matching_b2(const void *, size_t, uint32_t, void *, size_t, void *);

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    const auto path = std::filesystem::path(argv[1]);
    std::ofstream(path) << "error(0.1) D64 L0\n";
    const auto *api = matching_b2_info();
    const std::string config = "model=" + path.string();
    if (api->abi_version != 2 || api->init(nullptr) ||
        api->init((config + ";in_bytes=8;out_bytes=2").c_str()) ||
        api->init((config + ";in_bytes=9;out_bytes=1").c_str())) return 2;
    void *ctx = api->init((config + ";in_bytes=9;out_bytes=2").c_str());
    if (!ctx) return 3;
    std::array<uint8_t,9> bytes{};
    bytes.back() = 1;
    std::array<uint8_t,2> reply{};
    bool ok = true;
    for (uint32_t role : {0u,1u}) {
        ok &= matching_b2(bytes.data(),9,role,reply.data(),2,ctx)==2 &&
              reply[0]==1 && reply[1]==role;
    }
    ok &= matching_b2(bytes.data(),8,0,reply.data(),2,ctx)==SIZE_MAX;
    ok &= matching_b2(bytes.data(),9,2,reply.data(),2,ctx)==SIZE_MAX;
    ok &= matching_b2(bytes.data(),9,0,reply.data(),1,ctx)==SIZE_MAX;
    ok &= matching_b2(nullptr,9,0,reply.data(),2,ctx)==SIZE_MAX;
    ok &= matching_b2(bytes.data(),9,0,nullptr,2,ctx)==SIZE_MAX;
    ok &= matching_b2(bytes.data(),9,0,reply.data(),2,nullptr)==SIZE_MAX;
    bytes.back() = 2;
    ok &= matching_b2(bytes.data(),9,0,reply.data(),2,ctx)==SIZE_MAX;
    api->fini(ctx);
    std::filesystem::remove(path);
    return ok ? 0 : 4;
}
