#include <cstdio>
#include <numeric>

int main() {
    long long total = 0;
    long long divisible = 0;
    for (int a = 0; a <= 9; ++a) {
        for (int b = 0; b <= 9; ++b) {
            if (b == a) continue;
            for (int c = 0; c <= 9; ++c) {
                if (c == a || c == b) continue;
                for (int d = 0; d <= 9; ++d) {
                    if (d == a || d == b || d == c) continue;
                    for (int e = 0; e <= 9; ++e) {
                        if (e == a || e == b || e == c || e == d) continue;
                        const long long value =
                            a * 10000LL + b * 1000LL + c * 100LL + d * 10LL + e;
                        ++total;
                        if (value % 495 == 0) ++divisible;
                    }
                }
            }
        }
    }
    const long long divisor = std::gcd(divisible, total);
    std::printf("%lld/%lld\n", divisible / divisor, total / divisor);
    return 0;
}
