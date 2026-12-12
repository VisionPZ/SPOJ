#include <cstdio>

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        long long n = 0;
        if (std::scanf("%lld", &n) != 1) {
            return 0;
        }
        long long low = 0;
        long long high = 2000000;
        while (low < high) {
            long long mid = low + (high - low) / 2;
            if (mid * (mid + 1) / 2 + 1 >= n) {
                high = mid;
            } else {
                low = mid + 1;
            }
        }
        std::printf("%lld\n", low);
    }
    return 0;
}
