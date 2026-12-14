#include <cstdio>

static bool isPrime(int value) {
    if (value < 2) return false;
    for (int divisor = 2; divisor * divisor <= value; ++divisor) {
        if (value % divisor == 0) return false;
    }
    return true;
}

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) return 0;
    for (int index = 1; index <= tests; ++index) {
        int n;
        if (scanf("%d", &n) != 1) return 0;
        if (!isPrime(n)) {
            printf("%d:NOTPRIME\n", index);
        } else if (n == 3) {
            printf("%d:2\n", index);
        } else {
            printf("%d:1\n", index);
        }
    }
    return 0;
}
