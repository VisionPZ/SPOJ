#include <cstdio>

int main() {
    int tests;
    if (std::scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        int n;
        int m;
        if (std::scanf("%d %d", &n, &m) != 2) {
            return 0;
        }
        long long previous;
        if (std::scanf("%lld", &previous) != 1) {
            return 0;
        }
        long long collection = 0;
        long long bag = 0;
        long long lowestCollection = 0;
        long long lowestBag = 0;
        for (int index = 1; index < m; ++index) {
            long long current;
            if (std::scanf("%lld", &current) != 1) {
                return 0;
            }
            if (current > previous) {
                long long gain = current - previous;
                collection += gain;
                bag -= gain;
            } else if (current < previous) {
                long long loss = previous - current;
                collection -= loss;
                bag += loss;
            } else {
                collection -= 1;
            }
            if (collection < lowestCollection) {
                lowestCollection = collection;
            }
            if (bag < lowestBag) {
                lowestBag = bag;
            }
            previous = current;
        }
        long long needed = 1 - lowestCollection;
        if (needed < 1) {
            needed = 1;
        }
        if (needed > static_cast<long long>(n) + lowestBag) {
            std::printf("-1\n");
        } else {
            std::printf("%lld\n", needed);
        }
    }
    return 0;
}
