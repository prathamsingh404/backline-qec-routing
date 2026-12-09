#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <thread>
#include <vector>

extern "C" int matching_prepare(const char *) noexcept;
extern "C" void matching_release() noexcept;
extern "C" size_t matching_coprocessor(const void *, size_t, void *, size_t, void *) noexcept;

static bool reply_is(uint64_t bits, uint32_t id, uint8_t expected, uint8_t expected_id) {
    std::array<uint8_t,16> frame{};
    std::memcpy(frame.data(), &bits, 8);
    std::memcpy(frame.data()+8, &id, 4);
    std::array<uint8_t,2> reply{};
    return matching_coprocessor(frame.data(),frame.size(),reply.data(),2,nullptr)==2 &&
           reply[0]==expected && reply[1]==expected_id;
}

int main() {
    const char *model = "error(0.1) D0 L0";
    for (int trial=0; trial<8; ++trial) {
        if (matching_prepare(model) || !reply_is(1,0,1,0) || !reply_is(0,1,0,1)) return 1;
        if (!matching_prepare(nullptr) || !matching_prepare("bogus") ||
            !matching_prepare("error(0.1) D64 L0") || !matching_prepare("error(0.1) D0")) return 2;
        if (!reply_is(2,0,255,255) || !reply_is(0,2,255,255)) return 3;
        std::array<uint8_t,16> frame{};
        uint8_t out[2]={};
        if (matching_coprocessor(nullptr,16,out,2,nullptr)!=2 || out[0]!=255 ||
            matching_coprocessor(frame.data(),11,out,2,nullptr)!=2 || out[1]!=255 ||
            matching_coprocessor(frame.data(),16,out,1,nullptr)!=0 ||
            matching_coprocessor(frame.data(),16,nullptr,2,nullptr)!=0) return 4;
        std::atomic<bool> valid{true};
        std::vector<std::thread> threads;
        for (int t=0; t<4; ++t) {
            threads.emplace_back([&,t] {
                for (int i=0; i<100; ++i)
                    if (!reply_is(i%2,t%2,i%2,t%2)) valid.store(false);
            });
        }
        for (auto &thread : threads) thread.join();
        if (!valid) return 5;
        matching_release();
        matching_release();
        if (!reply_is(0,0,255,255)) return 6;
    }
    std::puts("Passed repeated graph lifetime, buffer, decoder-ID and concurrent decode checks.");
}
