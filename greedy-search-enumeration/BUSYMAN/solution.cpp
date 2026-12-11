#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    while (tests-- > 0) {
        int n;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        std::vector<std::pair<int, int>> activities(static_cast<size_t>(n));
        for (int i = 0; i < n; ++i) {
            int start;
            int end;
            if (scanf("%d %d", &start, &end) != 2) {
                return 0;
            }
            activities[static_cast<size_t>(i)] = {end, start};
        }
        std::sort(activities.begin(), activities.end());
        int done = 0;
        int last = -1;
        for (const auto& activity : activities) {
            if (activity.second >= last) {
                ++done;
                last = activity.first;
            }
        }
        printf("%d\n", done);
    }
    return 0;
}
