#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    char b[300];
    for (int index = 0; index < t; ++index) {
        long long a;
        int m;
        if (scanf("%lld %299s %d", &a, b, &m) != 3) return 1;
        if (m == 1) {
            printf("0\n");
            continue;
        }
        long long base = a % m;
        long long result = 1 % m;
        for (int position = 0; b[position] != '\0'; ++position) {
            long long square = result * result % m;
            result = square * result % m;
            int digit = b[position] - '0';
            for (int step = 0; step < digit; ++step) result = result * base % m;
        }
        printf("%lld\n", result);
    }
    return 0;
}
