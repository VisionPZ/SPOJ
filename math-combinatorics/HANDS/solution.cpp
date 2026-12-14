#include <cstdio>

int main() {
    int t = 0;
    if (std::scanf("%d", &t) != 1) {
        return 0;
    }
    for (int i = 0; i < t; ++i) {
        int sh = 0;
        int sm = 0;
        int eh = 0;
        int em = 0;
        if (std::scanf("%d:%d", &sh, &sm) != 2) {
            return 0;
        }
        if (std::scanf("%d:%d", &eh, &em) != 2) {
            return 0;
        }
        const int start = sh * 60 + sm;
        const int end = eh * 60 + em;
        std::printf("%d\n", (11 * end) / 720 - (11 * start) / 720);
    }
    return 0;
}
