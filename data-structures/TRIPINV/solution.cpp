#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    std::vector<int> a(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        if (scanf("%d", &a[i]) != 1) return 0;
    }
    std::vector<int> bit(static_cast<size_t>(n) + 1, 0);
    auto add = [&](int pos) {
        for (; pos <= n; pos += pos & -pos) ++bit[pos];
    };
    auto sum = [&](int pos) {
        int total = 0;
        for (; pos > 0; pos -= pos & -pos) total += bit[pos];
        return total;
    };
    std::vector<int> leftGreater(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        leftGreater[i] = i - sum(a[i]);
        add(a[i]);
    }
    std::fill(bit.begin(), bit.end(), 0);
    long long answer = 0;
    for (int i = n - 1; i >= 0; --i) {
        int rightSmaller = sum(a[i] - 1);
        answer += static_cast<long long>(leftGreater[i]) * rightSmaller;
        add(a[i]);
    }
    printf("%lld\n", answer);
    return 0;
}
