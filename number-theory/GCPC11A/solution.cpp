#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 1;
    while (t-- > 0) {
        long long n, k;
        if (scanf("%lld %lld", &n, &k) != 2) return 1;
        long long best = -1;
        for (long long d = 2; d * d <= k; d += (d == 2 ? 1 : 2)) {
            if (k % d != 0) continue;
            int a = 0;
            while (k % d == 0) {
                k /= d;
                ++a;
            }
            long long e = 0;
            for (long long m = n; m > 0;) {
                m /= d;
                e += m;
            }
            long long c = e / a;
            if (best < 0 || c < best) best = c;
        }
        if (k > 1) {
            long long e = 0;
            for (long long m = n; m > 0;) {
                m /= k;
                e += m;
            }
            if (best < 0 || e < best) best = e;
        }
        printf("%lld\n", best < 0 ? 0 : best);
    }
    return 0;
}
