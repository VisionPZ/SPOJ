#include <cstdio>

long long stern(long long n) {
    long long first = 0;
    long long second = 1;
    for (int bit = 62; bit >= 0; --bit) {
        if (((n >> bit) & 1LL) != 0) {
            first += second;
        } else {
            second += first;
        }
    }
    return first;
}

long long gcd(long long a, long long b) {
    while (b != 0) {
        long long rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}

int main() {
    long long a = 0;
    long long b = 0;
    while (std::scanf("%lld %lld", &a, &b) == 2) {
        if (a == 0 && b == 0) break;
        long long numerator = stern(a);
        long long denominator = stern(b + 1);
        long long divisor = gcd(numerator, denominator);
        std::printf("%lld/%lld\n", numerator / divisor, denominator / divisor);
    }
    return 0;
}
