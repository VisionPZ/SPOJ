#include <cstdio>
#include <cstring>

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    static char a[100005];
    static char b[100005];
    static char ab[200010];
    static char ba[200010];
    while (tests-- > 0) {
        if (scanf("%100000s %100000s", a, b) != 2) {
            return 0;
        }
        strcpy(ab, a);
        strcat(ab, b);
        strcpy(ba, b);
        strcat(ba, a);
        puts(strcmp(ab, ba) == 0 ? "YES" : "NO");
    }
    return 0;
}
