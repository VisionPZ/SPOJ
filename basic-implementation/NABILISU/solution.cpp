#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    for (int i = 1; i <= t; ++i) {
        int a, b, k;
        if (scanf("%d %d %d", &a, &b, &k) != 3) return 0;
        bool possible = k >= 1 && a == b + k;
        printf("Case %d: %s\n", i, possible ? "YES" : "NO");
    }
    return 0;
}
