#include <cstdint>
#include <cstdio>

static int64_t gcd64(int64_t a, int64_t b) {
    while (b != 0) {
        int64_t remainder = a % b;
        a = b;
        b = remainder;
    }
    return a;
}

int main() {
    int units;
    while (scanf("%d", &units) == 1 && units != -1) {
        int64_t first = 1;
        int64_t last = 1;
        for (int index = 0; index < units - 1; ++index) {
            int left;
            int right;
            if (scanf("%d %d", &left, &right) != 2) {
                return 1;
            }
            first *= left;
            last *= right;
            int64_t common = gcd64(first, last);
            first /= common;
            last /= common;
        }
        printf("%lld %lld\n", static_cast<long long>(first),
               static_cast<long long>(last));
    }
    return 0;
}
