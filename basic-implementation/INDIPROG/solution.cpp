#include <cstdio>
#include <cstdlib>

int main() {
    long long m = 0;
    long long n = 0;
    while (scanf("%lld %lld", &m, &n) == 2) {
        if (m == -1 && n == -1) {
            break;
        }
        long long best = std::llabs(20 * m);
        long long bestK = 0;
        for (long long k = 1; k <= 20; ++k) {
            long long diff = std::llabs(k * n - 20 * m);
            if (diff <= best) {
                best = diff;
                bestK = k;
            }
        }
        best = std::llabs(100 * m);
        long long bestP = 0;
        for (long long p = 1; p <= 100; ++p) {
            long long diff = std::llabs(p * n - 100 * m);
            if (diff <= best) {
                best = diff;
                bestP = p;
            }
        }
        char bar[21];
        for (int i = 0; i < 20; ++i) {
            bar[i] = i < bestK ? '*' : '-';
        }
        bar[20] = '\0';
        char pct[32];
        snprintf(pct, sizeof(pct), "%lld%%", bestP);
        int len = 0;
        while (pct[len] != '\0') {
            ++len;
        }
        int left = (20 - len + 1) / 2;
        int right = 20 - len - left;
        char line[21];
        for (int i = 0; i < left; ++i) {
            line[i] = bar[i];
        }
        for (int i = 0; i < len; ++i) {
            line[left + i] = pct[i];
        }
        for (int i = 0; i < right; ++i) {
            line[left + len + i] = bar[left + len + i];
        }
        line[20] = '\0';
        printf("%s\n", line);
    }
    return 0;
}
