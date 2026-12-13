#include <cstdio>

int main() {
    int n = 0;
    int b = 0;
    while (std::scanf("%d %d", &n, &b) == 2) {
        if (n == 0 && b == 0) {
            break;
        }
        int values[91];
        for (int index = 0; index < b; ++index) {
            if (std::scanf("%d", &values[index]) != 1) {
                return 0;
            }
        }
        bool reachable[91] = {false};
        reachable[0] = true;
        for (int first = 0; first < b; ++first) {
            for (int second = first + 1; second < b; ++second) {
                int difference = values[first] - values[second];
                if (difference < 0) {
                    difference = -difference;
                }
                if (difference <= n) {
                    reachable[difference] = true;
                }
            }
        }
        bool complete = true;
        for (int value = 0; value <= n; ++value) {
            if (!reachable[value]) {
                complete = false;
                break;
            }
        }
        std::printf("%c\n", complete ? 'Y' : 'N');
    }
    return 0;
}
