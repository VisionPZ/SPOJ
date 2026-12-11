#include <cstdio>

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        int n = 0;
        if (std::scanf("%d", &n) != 1) {
            break;
        }
        std::printf("%d\n", (n % 2 == 1) ? 0 : 1);
    }
    return 0;
}
