#include <cmath>
#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    while (t-- > 0) {
        int n, st, en;
        if (scanf("%d %d %d", &n, &st, &en) != 3) return 1;
        int eu[16], ev[16], ec[16];
        long long wsum[16];
        for (int i = 1; i <= n; ++i) wsum[i] = 0;
        for (int i = 0; i < n - 1; ++i) {
            if (scanf("%d %d %d", &eu[i], &ev[i], &ec[i]) != 3) return 1;
            wsum[eu[i]] += ec[i];
            wsum[ev[i]] += ec[i];
        }
        if (st == en) {
            printf("0.00000\n");
            continue;
        }
        int idx[16];
        int m = 0;
        for (int i = 1; i <= n; ++i) {
            if (i == en) {
                idx[i] = -1;
            } else {
                idx[i] = m++;
            }
        }
        double a[15][16];
        for (int r = 0; r < m; ++r)
            for (int c = 0; c <= m; ++c) a[r][c] = 0.0;
        for (int i = 1; i <= n; ++i) {
            if (i == en) continue;
            a[idx[i]][idx[i]] = 1.0;
            a[idx[i]][m] = 1.0;
        }
        for (int i = 0; i < n - 1; ++i) {
            int u = eu[i], v = ev[i];
            if (u != en && v != en) {
                a[idx[u]][idx[v]] -= (double)ec[i] / (double)wsum[u];
                a[idx[v]][idx[u]] -= (double)ec[i] / (double)wsum[v];
            }
        }
        for (int col = 0; col < m; ++col) {
            int piv = col;
            double best = std::fabs(a[col][col]);
            for (int r = col + 1; r < m; ++r) {
                double val = std::fabs(a[r][col]);
                if (val > best) {
                    best = val;
                    piv = r;
                }
            }
            if (piv != col)
                for (int c = col; c <= m; ++c) {
                    double tmp = a[col][c];
                    a[col][c] = a[piv][c];
                    a[piv][c] = tmp;
                }
            for (int r = col + 1; r < m; ++r) {
                double f = a[r][col] / a[col][col];
                if (f == 0.0) continue;
                for (int c = col; c <= m; ++c) a[r][c] -= f * a[col][c];
            }
        }
        double x[15];
        for (int r = m - 1; r >= 0; --r) {
            double s = a[r][m];
            for (int c = r + 1; c < m; ++c) s -= a[r][c] * x[c];
            x[r] = s / a[r][r];
        }
        printf("%.5f\n", x[idx[st]]);
    }
    return 0;
}
