#include <cstdio>

static long long countAllOddDigits(long long n) {
    if (n <= 0) return 0;
    int digits[12];
    int length = 0;
    for (long long value = n; value > 0; value /= 10) {
        digits[length++] = static_cast<int>(value % 10);
    }
    long long total = 0;
    long long shorter = 1;
    for (int len = 1; len < length; ++len) {
        shorter *= 5;
        total += shorter;
    }
    bool tight = true;
    for (int i = length - 1; i >= 0 && tight; --i) {
        int digit = digits[i];
        int smallerOdd = 0;
        for (int odd = 1; odd <= 9; odd += 2) {
            if (odd < digit) ++smallerOdd;
        }
        long long suffix = 1;
        for (int k = 0; k < i; ++k) suffix *= 5;
        total += static_cast<long long>(smallerOdd) * suffix;
        if (digit % 2 == 0) tight = false;
    }
    if (tight) ++total;
    return total;
}

int main() {
    int cases = 0;
    if (std::scanf("%d", &cases) != 1) return 0;
    for (int index = 0; index < cases; ++index) {
        long long left = 0;
        long long right = 0;
        if (std::scanf("%lld %lld", &left, &right) != 2) return 0;
        long long span = right - left + 1;
        long long oddProduct = countAllOddDigits(right) - countAllOddDigits(left - 1);
        std::printf("%lld\n", span - oddProduct);
    }
    return 0;
}
