#include <cstdio>

int main() {
    int n, m;
    while (std::scanf("%d %d", &n, &m) == 2) {
        if (n == 0 && m == 0) {
            break;
        }
        static int callStart[10000];
        static int callEnd[10000];
        for (int i = 0; i < n; ++i) {
            int source, destination, start, duration;
            if (std::scanf("%d %d %d %d", &source, &destination, &start, &duration) != 4) {
                return 0;
            }
            callStart[i] = start;
            callEnd[i] = start + duration;
        }
        for (int j = 0; j < m; ++j) {
            int start, duration;
            if (std::scanf("%d %d", &start, &duration) != 2) {
                return 0;
            }
            const int end = start + duration;
            int count = 0;
            for (int i = 0; i < n; ++i) {
                if (callStart[i] < end && start < callEnd[i]) {
                    ++count;
                }
            }
            std::printf("%d\n", count);
        }
    }
    return 0;
}
