#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    long long binomial[13][13];
    for (int n = 0; n <= 12; ++n) {
        binomial[n][0] = 1;
        binomial[n][n] = 1;
        for (int k = 1; k < n; ++k) {
            binomial[n][k] = binomial[n - 1][k - 1] + binomial[n - 1][k];
        }
    }
    while (t-- > 0) {
        int r, c;
        if (scanf("%d %d", &r, &c) != 2) return 0;
        printf("%lld\n", binomial[r + c - 2][r - 1]);
    }
    return 0;
}
