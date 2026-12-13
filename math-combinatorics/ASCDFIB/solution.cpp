#include <cstdio>

static const int MOD = 100000;
static const int PERIOD_LENGTH = 150000;
static const int OUTPUT_LIMIT = 100;

static int period[PERIOD_LENGTH];
static int period_count[MOD];
static long long counts[MOD];

int main() {
    period[0] = 0;
    period[1] = 1;
    for (int i = 2; i < PERIOD_LENGTH; ++i) {
        period[i] = (period[i - 1] + period[i - 2]) % MOD;
    }
    for (int i = 0; i < PERIOD_LENGTH; ++i) {
        ++period_count[period[i]];
    }
    int test_cases;
    if (scanf("%d", &test_cases) != 1) {
        return 0;
    }
    for (int tc = 1; tc <= test_cases; ++tc) {
        int a;
        int b;
        if (scanf("%d %d", &a, &b) != 2) {
            return 0;
        }
        long long terms = static_cast<long long>(b) + 1;
        long long full_periods = terms / PERIOD_LENGTH;
        int rest = static_cast<int>(terms % PERIOD_LENGTH);
        int index = (a - 1) % PERIOD_LENGTH;
        for (int value = 0; value < MOD; ++value) {
            counts[value] = full_periods * period_count[value];
        }
        for (int i = 0; i < rest; ++i) {
            ++counts[period[index]];
            ++index;
            if (index == PERIOD_LENGTH) {
                index = 0;
            }
        }
        printf("Case %d:", tc);
        int printed = 0;
        for (int value = 0; value < MOD && printed < OUTPUT_LIMIT; ++value) {
            while (counts[value] > 0 && printed < OUTPUT_LIMIT) {
                printf(" %d", value);
                --counts[value];
                ++printed;
            }
        }
        printf("\n");
    }
    return 0;
}
