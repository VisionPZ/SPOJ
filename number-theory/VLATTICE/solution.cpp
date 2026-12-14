#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int testCount = 0;
    if (std::scanf("%d", &testCount) != 1) {
        return 0;
    }
    std::vector<int> queries(testCount);
    int limit = 1;
    for (int index = 0; index < testCount; ++index) {
        if (std::scanf("%d", &queries[index]) != 1) {
            return 0;
        }
        limit = std::max(limit, queries[index]);
    }
    std::vector<int> mobius(limit + 1, 0);
    std::vector<int> prefixMobius(limit + 1, 0);
    std::vector<char> composite(limit + 1, 0);
    std::vector<int> primes;
    mobius[1] = 1;
    for (int value = 2; value <= limit; ++value) {
        if (!composite[value]) {
            primes.push_back(value);
            mobius[value] = -1;
        }
        for (int prime : primes) {
            long long multiple = 1LL * prime * value;
            if (multiple > limit) {
                break;
            }
            composite[multiple] = 1;
            if (value % prime == 0) {
                mobius[multiple] = 0;
                break;
            }
            mobius[multiple] = -mobius[value];
        }
    }
    for (int value = 1; value <= limit; ++value) {
        prefixMobius[value] = prefixMobius[value - 1] + mobius[value];
    }
    for (int index = 0; index < testCount; ++index) {
        long long n = queries[index];
        long long answer = 0;
        for (long long left = 1; left <= n;) {
            long long quotient = n / left;
            long long right = n / quotient;
            long long muSum = prefixMobius[right] - prefixMobius[left - 1];
            long long cube = quotient * quotient * quotient;
            answer += muSum * (3 * quotient * (quotient + 1) + cube);
            left = right + 1;
        }
        std::printf("%lld\n", answer);
    }
    return 0;
}
