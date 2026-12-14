#include <cstdio>
#include <vector>

static const long long MOD = 1000000007LL;

static long long power(long long base, long long exponent) {
    long long result = 1;
    base %= MOD;
    while (exponent > 0) {
        if (exponent & 1) result = result * base % MOD;
        base = base * base % MOD;
        exponent >>= 1;
    }
    return result;
}

int main() {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    std::vector<int> counts((size_t)n);
    std::vector<int> values;
    values.reserve((size_t)1 << 20);
    int maxValue = 1;
    for (int i = 0; i < n; i++) {
        int m;
        if (std::scanf("%d", &m) != 1) return 0;
        counts[(size_t)i] = m;
        for (int j = 0; j < m; j++) {
            int a;
            if (std::scanf("%d", &a) != 1) return 0;
            values.push_back(a);
            if (a > maxValue) maxValue = a;
        }
    }
    std::vector<int> spf((size_t)maxValue + 1, 0);
    for (int i = 2; i <= maxValue; i++) {
        if (spf[(size_t)i] == 0) {
            spf[(size_t)i] = i;
            if ((long long)i * i <= maxValue) {
                for (long long j = (long long)i * i; j <= maxValue; j += i) {
                    if (spf[(size_t)j] == 0) spf[(size_t)j] = i;
                }
            }
        }
    }
    std::vector<int> stamp((size_t)maxValue + 1, -1);
    std::vector<int> numberExp((size_t)maxValue + 1, 0);
    std::vector<int> minExp((size_t)maxValue + 1, 0);
    std::vector<int> occurrences((size_t)maxValue + 1, 0);
    std::vector<int> primes;
    primes.reserve((size_t)1 << 16);
    std::vector<int> distinct;
    distinct.reserve(16);
    size_t position = 0;
    for (int i = 0; i < n; i++) {
        int m = counts[(size_t)i];
        distinct.clear();
        for (int j = 0; j < m; j++) {
            int a = values[position++];
            while (a > 1) {
                int p = spf[(size_t)a];
                int e = 0;
                do {
                    a /= p;
                    e++;
                } while (a % p == 0);
                if (stamp[(size_t)p] != i) {
                    stamp[(size_t)p] = i;
                    numberExp[(size_t)p] = e;
                    distinct.push_back(p);
                } else {
                    numberExp[(size_t)p] += e;
                }
            }
        }
        for (size_t k = 0; k < distinct.size(); k++) {
            int p = distinct[k];
            if (occurrences[(size_t)p] == 0) {
                primes.push_back(p);
                minExp[(size_t)p] = numberExp[(size_t)p];
            } else if (numberExp[(size_t)p] < minExp[(size_t)p]) {
                minExp[(size_t)p] = numberExp[(size_t)p];
            }
            occurrences[(size_t)p]++;
        }
    }
    long long answer = 1;
    for (size_t k = 0; k < primes.size(); k++) {
        int p = primes[k];
        if (occurrences[(size_t)p] == n) {
            answer = answer * power(p, minExp[(size_t)p]) % MOD;
        }
    }
    std::printf("%lld\n", answer);
    return 0;
}
