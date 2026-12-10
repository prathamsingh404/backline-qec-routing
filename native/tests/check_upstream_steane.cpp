// Link this independent contract test with the pinned upstream responder.
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>

extern "C" std::size_t steane_coprocessor(const void*, std::size_t, std::uint32_t,
                                         void*, std::size_t, void*);

#ifdef QEC_CHECK_CATALYST_ABI
#include "TransportABI.h"
#include <type_traits>
static_assert(std::is_same_v<decltype(&steane_coprocessor), CatalystCoprocessorFn>);
#endif

int main() {
    // Each column gives the three checks flipped by an X or Z on that wire.
    constexpr std::array<unsigned, 7> columns = {4, 6, 7, 5, 2, 3, 1};
    std::array<std::uint8_t, 3> checks{};
    std::int64_t index = 0;
    for (int expected = -1; expected < 7; ++expected) {
        const unsigned syndrome = expected < 0 ? 0 : columns[expected];
        for (unsigned i = 0; i < checks.size(); ++i) {
            checks[i] = (syndrome >> (2-i)) & 1u;
        }
        for (std::uint32_t id : {0u, 1u}) {
            index = -2;
            const auto size = steane_coprocessor(checks.data(), checks.size(), id,
                                                 &index, sizeof(index), nullptr);
            if (size != sizeof(index) || index != expected) {
                return 1;
            }
        }
    }
    if (steane_coprocessor(nullptr, 3, 0, &index, 8, nullptr) != 0 ||
        steane_coprocessor(checks.data(), 2, 0, &index, 8, nullptr) != 0 ||
        steane_coprocessor(checks.data(), 3, 0, nullptr, 8, nullptr) != 0 ||
        steane_coprocessor(checks.data(), 3, 0, &index, 7, nullptr) != 0) {
        return 2;
    }
    std::cout << "Passed 16 Steane replies and four invalid buffer cases.\n";
}
