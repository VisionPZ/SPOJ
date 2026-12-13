#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int rowCount;
    while (std::scanf("%d", &rowCount) == 1) {
        if (rowCount == 0) {
            break;
        }
        int lengths[5] = {0, 0, 0, 0, 0};
        bool complete = true;
        for (int index = 0; index < rowCount; ++index) {
            int length;
            if (std::scanf("%d", &length) != 1) {
                complete = false;
                break;
            }
            if (index < 5) {
                lengths[index] = length;
            }
        }
        if (!complete) {
            break;
        }
        std::sort(lengths, lengths + 5, [](int left, int right) { return left > right; });
        size_t width[5];
        for (int index = 0; index < 5; ++index) {
            width[index] = static_cast<size_t>(lengths[index]) + 1;
        }
        const size_t total = width[0] * width[1] * width[2] * width[3] * width[4];
        std::vector<unsigned long long> ways(total, 0);
        auto position = [&width](int a0, int a1, int a2, int a3, int a4) -> size_t {
            return ((((static_cast<size_t>(a0) * width[1] + static_cast<size_t>(a1)) * width[2] +
                      static_cast<size_t>(a2)) * width[3] + static_cast<size_t>(a3)) * width[4] +
                    static_cast<size_t>(a4));
        };
        ways[0] = 1;
        for (int a0 = 0; a0 <= lengths[0]; ++a0) {
            for (int a1 = 0; a1 <= lengths[1]; ++a1) {
                for (int a2 = 0; a2 <= lengths[2]; ++a2) {
                    for (int a3 = 0; a3 <= lengths[3]; ++a3) {
                        for (int a4 = 0; a4 <= lengths[4]; ++a4) {
                            if (a0 == 0 && a1 == 0 && a2 == 0 && a3 == 0 && a4 == 0) {
                                continue;
                            }
                            const int filled[5] = {a0, a1, a2, a3, a4};
                            unsigned long long sum = 0;
                            for (int row = 0; row < 5; ++row) {
                                if (filled[row] == 0) {
                                    continue;
                                }
                                if (row + 1 < 5 && filled[row] <= filled[row + 1]) {
                                    continue;
                                }
                                int previous[5] = {a0, a1, a2, a3, a4};
                                --previous[row];
                                sum += ways[position(previous[0], previous[1], previous[2],
                                                     previous[3], previous[4])];
                            }
                            ways[position(a0, a1, a2, a3, a4)] = sum;
                        }
                    }
                }
            }
        }
        std::printf("%llu\n", ways[position(lengths[0], lengths[1], lengths[2], lengths[3],
                                           lengths[4])]);
    }
    return 0;
}
