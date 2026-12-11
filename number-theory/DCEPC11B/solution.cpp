#include <cstdio>

long long power(long long base, long long exponent, long long modulus) {
    long long result = 1 % modulus;
    base %= modulus;
    while (exponent > 0) {
        if ((exponent & 1) != 0) {
            result = result * base % modulus;
        }
        base = base * base % modulus;
        exponent >>= 1;
    }
    return result;
}

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        long long n = 0;
        long long p = 0;
        if (std::scanf("%lld %lld", &n, &p) != 2) {
            break;
        }
        if (n >= p) {
            std::printf("0\n");
            continue;
        }
        long long product = 1;
        for (long long k = n + 1; k <= p - 1; ++k) {
            product = product * k % p;
        }
        const long long inverse = power(product, p - 2, p);
        std::printf("%lld\n", (p - inverse) % p);
    }
    return 0;
}
