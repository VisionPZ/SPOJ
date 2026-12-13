#include <cstdio>

int main() {
    const int MAXN = 10000;
    const long long MOD = 1000000007LL;
    static int spf[MAXN + 1];
    static long long lcm[MAXN + 1];
    for (int i = 2; i <= MAXN; ++i) {
        if (spf[i] == 0) {
            for (int j = i; j <= MAXN; j += i) {
                if (spf[j] == 0) {
                    spf[j] = i;
                }
            }
        }
    }
    lcm[1] = 1;
    for (int n = 2; n <= MAXN; ++n) {
        int rest = n;
        int p = spf[n];
        while (rest % p == 0) {
            rest /= p;
        }
        lcm[n] = lcm[n - 1] * (rest == 1 ? p : 1) % MOD;
    }
    int t = 0;
    if (scanf("%d", &t) != 1) {
        return 0;
    }
    while (t-- > 0) {
        int n = 0;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        printf("%lld\n", lcm[n]);
    }
    return 0;
}
