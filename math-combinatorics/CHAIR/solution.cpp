#include <cstdio>

namespace {

const long long MOD = 1000000003LL;
const int LIMIT = 1000;
int choose[LIMIT + 1][LIMIT + 1];

void build() {
    choose[0][0] = 1;
    for (int row = 1; row <= LIMIT; ++row) {
        choose[row][0] = 1;
        for (int column = 1; column <= row; ++column) {
            choose[row][column] =
                (int)(((long long)choose[row - 1][column - 1] + choose[row - 1][column]) % MOD);
        }
    }
}

int binom(int a, int b) {
    if (b < 0 || a < 0 || b > a || a > LIMIT) {
        return 0;
    }
    return choose[a][b];
}

}

int main() {
    build();
    int n = 0;
    int k = 0;
    while (std::scanf("%d %d", &n, &k) == 2) {
        long long answer = (binom(n - k, k) + (long long)binom(n - k - 1, k - 1)) % MOD;
        std::printf("%lld\n", answer);
    }
    return 0;
}
