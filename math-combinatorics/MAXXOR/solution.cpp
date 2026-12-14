#include <cstdio>

int main() {
    long long left = 0;
    long long right = 0;
    while (std::scanf("%lld %lld", &left, &right) == 2) {
        if (left > right) {
            long long temporary = left;
            left = right;
            right = temporary;
        }
        if (left == right) {
            std::printf("0\n");
            continue;
        }
        unsigned long long span = static_cast<unsigned long long>(left ^ right);
        unsigned long long mask = 1;
        while (span >>= 1) {
            mask = (mask << 1) | 1;
        }
        std::printf("%llu\n", mask);
    }
    return 0;
}
