#include <cmath>
#include <cstdio>
#include <vector>

int main() {
    int query_count;
    if (scanf("%d", &query_count) != 1) {
        return 0;
    }
    std::vector<int> queries(static_cast<size_t>(query_count));
    int largest = 0;
    for (int i = 0; i < query_count; ++i) {
        if (scanf("%d", &queries[static_cast<size_t>(i)]) != 1) {
            return 0;
        }
        if (queries[static_cast<size_t>(i)] > largest) {
            largest = queries[static_cast<size_t>(i)];
        }
    }
    int limit = 32;
    if (largest >= 6) {
        double n = static_cast<double>(largest);
        limit = static_cast<int>(n * (std::log(n) + std::log(std::log(n)))) + 10;
    }
    std::vector<char> composite(static_cast<size_t>(limit / 2 + 1), 0);
    composite[0] = 1;
    for (long long value = 3; value * value <= limit; value += 2) {
        if (composite[static_cast<size_t>(value / 2)] == 0) {
            for (long long multiple = value * value; multiple <= limit;
                 multiple += 2 * value) {
                composite[static_cast<size_t>(multiple / 2)] = 1;
            }
        }
    }
    std::vector<int> primes;
    primes.reserve(static_cast<size_t>(largest));
    primes.push_back(2);
    for (int index = 1; index <= limit / 2 && static_cast<int>(primes.size()) < largest;
         ++index) {
        if (composite[static_cast<size_t>(index)] == 0) {
            primes.push_back(2 * index + 1);
        }
    }
    for (int i = 0; i < query_count; ++i) {
        printf("%d\n", primes[static_cast<size_t>(queries[static_cast<size_t>(i)] - 1)]);
    }
    return 0;
}
