#include <cstdint>
#include <cstdio>

int main() {
    long long n = 0;
    while (std::scanf("%lld", &n) == 1 && n != 0) {
        unsigned long long value = static_cast<unsigned long long>(n);
        unsigned long long numerator = 1;
        unsigned long long denominator = 1;
        int top = 63;
        while (top > 0 && ((value >> top) & 1ULL) == 0ULL) {
            --top;
        }
        for (int bit = top - 1; bit >= 0; --bit) {
            if (((value >> bit) & 1ULL) != 0ULL) {
                numerator += denominator;
            } else {
                denominator += numerator;
            }
        }
        std::printf("%llu/%llu\n", numerator, denominator);
    }
    return 0;
}
