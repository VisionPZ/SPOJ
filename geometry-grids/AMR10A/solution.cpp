#include <cstdio>
#include <algorithm>

using i128 = __int128;

static i128 abs128(i128 value) {
    return value < 0 ? -value : value;
}

int main() {
    int n = 0;
    int q = 0;
    if (scanf("%d %d", &n, &q) != 2) {
        return 0;
    }
    static long long x[50000];
    static long long y[50000];
    static i128 prefix[50000];
    for (int i = 0; i < n; ++i) {
        if (scanf("%lld %lld", &x[i], &y[i]) != 2) {
            return 0;
        }
    }
    prefix[0] = 0;
    for (int i = 1; i < n; ++i) {
        prefix[i] = prefix[i - 1] + (i128)x[i - 1] * y[i] - (i128)y[i - 1] * x[i];
    }
    i128 total = prefix[n - 1] + (i128)x[n - 1] * y[0] - (i128)y[n - 1] * x[0];
    total = abs128(total);
    for (int query = 0; query < q; ++query) {
        int a = 0;
        int b = 0;
        if (scanf("%d %d", &a, &b) != 2) {
            return 0;
        }
        if (a > b) {
            std::swap(a, b);
        }
        i128 part = prefix[b] - prefix[a] + (i128)x[b] * y[a] - (i128)y[b] * x[a];
        part = abs128(part);
        i128 other = total - part;
        i128 small = part < other ? part : other;
        long long whole = (long long)(small / 2);
        int half = (int)(small % 2) * 5;
        printf("%lld.%d\n", whole, half);
    }
    return 0;
}
