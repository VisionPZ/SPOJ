#include <cstdio>

int main() {
    int x = 0;
    if (std::scanf("%d", &x) != 1) {
        return 1;
    }
    if (x == 1) {
        std::printf("1\n");
        return 0;
    }
    if (x % 2 != 0) {
        std::printf("0\n");
        return 0;
    }
    int exponent = 0;
    while (x % 2 == 0) {
        x /= 2;
        ++exponent;
    }
    std::printf("%d\n", 2 * exponent);
    return 0;
}
