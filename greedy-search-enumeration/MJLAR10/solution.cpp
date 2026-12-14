#include <algorithm>
#include <cstdio>

int main() {
    int a, b, c, x, y;
    while (scanf("%d %d %d %d %d", &a, &b, &c, &x, &y) == 5) {
        if (a == 0 && b == 0 && c == 0 && x == 0 && y == 0) {
            break;
        }
        int princess[3] = {a, b, c};
        std::sort(princess, princess + 3);
        int answer = -1;
        for (int z = 1; z <= 52; ++z) {
            if (z == a || z == b || z == c || z == x || z == y) {
                continue;
            }
            int prince[3] = {x, y, z};
            std::sort(prince, prince + 3);
            int wins = 0;
            int i = 0;
            for (int j = 0; j < 3 && i < 3; ++j) {
                while (i < 3 && princess[i] <= prince[j]) {
                    ++i;
                }
                if (i < 3) {
                    ++wins;
                    ++i;
                }
            }
            if (wins <= 1) {
                answer = z;
                break;
            }
        }
        printf("%d\n", answer);
    }
    return 0;
}
