#include <bitset>
#include <cstdio>

int main() {
    const int max_sum = 100 * 1000;
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        int n = 0;
        if (std::scanf("%d", &n) != 1) {
            break;
        }
        std::bitset<max_sum + 1> reachable;
        reachable[0] = 1;
        for (int j = 0; j < n; ++j) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 0;
            }
            reachable |= reachable << value;
        }
        long long total = 0;
        for (int sum = 1; sum <= max_sum; ++sum) {
            if (reachable[sum]) {
                total += sum;
            }
        }
        std::printf("%lld\n", total);
    }
    return 0;
}
