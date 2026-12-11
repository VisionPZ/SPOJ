#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int n;
    if (scanf("%d", &n) != 1) {
        return 0;
    }
    std::vector<long long> values(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        int value;
        if (scanf("%d", &value) != 1) {
            return 0;
        }
        values[static_cast<size_t>(i)] = value;
    }
    std::vector<long long> left;
    std::vector<long long> right;
    left.reserve(static_cast<size_t>(n) * static_cast<size_t>(n) * static_cast<size_t>(n));
    right.reserve(static_cast<size_t>(n) * static_cast<size_t>(n) * static_cast<size_t>(n));
    for (long long a : values) {
        for (long long b : values) {
            long long product = a * b;
            for (long long c : values) {
                left.push_back(product + c);
            }
        }
    }
    for (long long d : values) {
        if (d == 0) {
            continue;
        }
        for (long long e : values) {
            for (long long f : values) {
                right.push_back(d * (e + f));
            }
        }
    }
    std::sort(left.begin(), left.end());
    std::sort(right.begin(), right.end());
    long long answer = 0;
    size_t i = 0;
    size_t j = 0;
    while (i < left.size() && j < right.size()) {
        if (left[i] < right[j]) {
            ++i;
        } else if (left[i] > right[j]) {
            ++j;
        } else {
            long long value = left[i];
            size_t i2 = i;
            size_t j2 = j;
            while (i2 < left.size() && left[i2] == value) {
                ++i2;
            }
            while (j2 < right.size() && right[j2] == value) {
                ++j2;
            }
            answer += static_cast<long long>(i2 - i) * static_cast<long long>(j2 - j);
            i = i2;
            j = j2;
        }
    }
    printf("%lld\n", answer);
    return 0;
}
