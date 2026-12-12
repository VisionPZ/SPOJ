#include <cstdio>
#include <numeric>

int main() {
    long long limit = 0;
    int declared = 0;
    if (std::scanf("%lld %d", &limit, &declared) != 2) {
        return 0;
    }
    long long raw[15] = {};
    int read = 0;
    for (int index = 0; index < declared; ++index) {
        long long value = 0;
        if (std::scanf("%lld", &value) != 1) {
            return 0;
        }
        if (value > 0) {
            raw[read++] = value;
        }
    }
    long long values[15] = {};
    int count = 0;
    for (int index = 0; index < read; ++index) {
        bool dominated = false;
        for (int other = 0; other < read; ++other) {
            if (other == index) {
                continue;
            }
            if (raw[index] % raw[other] == 0 &&
                (raw[other] != raw[index] || other < index)) {
                dominated = true;
                break;
            }
        }
        if (!dominated) {
            values[count++] = raw[index];
        }
    }
    long long cancelled = 0;
    int masks = 1 << count;
    for (int mask = 1; mask < masks; ++mask) {
        long long lcm = 1;
        int bits = 0;
        bool fits = true;
        for (int index = 0; index < count; ++index) {
            if ((mask & (1 << index)) == 0) {
                continue;
            }
            ++bits;
            long long factor = values[index] / std::gcd(lcm, values[index]);
            if (lcm > limit / factor) {
                fits = false;
                break;
            }
            lcm *= factor;
        }
        if (!fits) {
            continue;
        }
        long long multiples = limit / lcm;
        if ((bits & 1) != 0) {
            cancelled += multiples;
        } else {
            cancelled -= multiples;
        }
    }
    std::printf("%lld\n", limit - cancelled);
    return 0;
}
