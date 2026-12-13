#include <cstdio>

int main() {
    long long money[8];
    for (int i = 0; i < 8; ++i) {
        if (std::scanf("%lld", &money[i]) != 1) {
            return 1;
        }
    }
    int pairs = 0;
    if (std::scanf("%d", &pairs) != 1) {
        return 1;
    }
    unsigned conflict[8] = {};
    for (int i = 0; i < pairs; ++i) {
        int first = 0;
        int second = 0;
        if (std::scanf("%d %d", &first, &second) != 2) {
            return 1;
        }
        --first;
        --second;
        if (first < 0 || first > 7 || second < 0 || second > 7) {
            continue;
        }
        conflict[first] |= 1u << second;
        conflict[second] |= 1u << first;
    }
    long long best = 0;
    for (unsigned mask = 0; mask < 256u; ++mask) {
        bool valid = true;
        for (int member = 0; member < 8 && valid; ++member) {
            if (((mask >> member) & 1u) != 0 && (conflict[member] & mask) != 0) {
                valid = false;
            }
        }
        if (!valid) {
            continue;
        }
        long long pooled = 0;
        for (int member = 0; member < 8; ++member) {
            if (((mask >> member) & 1u) != 0) {
                pooled += money[member];
            }
        }
        if (pooled > best) {
            best = pooled;
        }
    }
    std::printf("%lld\n", best);
    return 0;
}
