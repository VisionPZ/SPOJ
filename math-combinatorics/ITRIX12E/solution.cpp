#include <cstdio>
#include <cstring>

static const long long MOD = 1000000007LL;

struct Mat {
    long long a[10][10];
};

static Mat mul(const Mat &x, const Mat &y) {
    Mat r;
    memset(&r, 0, sizeof(r));
    for (int i = 0; i < 10; ++i) {
        for (int k = 0; k < 10; ++k) {
            if (x.a[i][k] == 0) continue;
            for (int j = 0; j < 10; ++j) {
                r.a[i][j] = (r.a[i][j] + x.a[i][k] * y.a[k][j]) % MOD;
            }
        }
    }
    return r;
}

int main() {
    Mat base;
    memset(&base, 0, sizeof(base));
    int prime[19] = {0};
    for (int x = 2; x <= 18; ++x) {
        int ok = 1;
        for (int d = 2; d * d <= x; ++d) {
            if (x % d == 0) {
                ok = 0;
                break;
            }
        }
        prime[x] = ok;
    }
    for (int i = 0; i < 9; ++i) {
        for (int j = 0; j < 9; ++j) {
            if (prime[i + 1 + j + 1]) base.a[i][j] = 1;
        }
    }
    for (int j = 0; j < 9; ++j) {
        long long s = 0;
        for (int i = 0; i < 9; ++i) s += base.a[i][j];
        base.a[9][j] = s;
    }
    base.a[9][9] = 1;

    static Mat pw[30];
    pw[0] = base;
    for (int k = 1; k < 30; ++k) pw[k] = mul(pw[k - 1], pw[k - 1]);

    static Mat chunk[4][256];
    for (int k = 0; k < 4; ++k) {
        for (int i = 0; i < 10; ++i) {
            for (int j = 0; j < 10; ++j) chunk[k][0].a[i][j] = (i == j) ? 1 : 0;
        }
        for (int c = 1; c < 256; ++c) chunk[k][c] = mul(chunk[k][c - 1], pw[8 * k]);
    }

    int t;
    if (scanf("%d", &t) != 1) return 0;
    while (t-- > 0) {
        long long n;
        if (scanf("%lld", &n) != 1) return 0;
        if (n == 1) {
            printf("4\n");
            continue;
        }
        long long state[10];
        for (int i = 0; i < 9; ++i) {
            long long s = 0;
            for (int j = 0; j < 9; ++j) s += base.a[i][j];
            state[i] = s;
        }
        state[9] = 33;
        unsigned long long e = static_cast<unsigned long long>(n - 2);
        for (int k = 0; k < 4; ++k) {
            int c = static_cast<int>((e >> (8 * k)) & 255ULL);
            if (c == 0) continue;
            long long next[10];
            for (int i = 0; i < 10; ++i) {
                unsigned long long s = 0;
                for (int j = 0; j < 10; ++j) {
                    s += static_cast<unsigned long long>(chunk[k][c].a[i][j]) *
                         static_cast<unsigned long long>(state[j]);
                }
                next[i] = static_cast<long long>(s % static_cast<unsigned long long>(MOD));
            }
            memcpy(state, next, sizeof(state));
        }
        printf("%lld\n", state[9]);
    }
    return 0;
}
