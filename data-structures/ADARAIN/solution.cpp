#include <cstdio>
#include <vector>

int main() {
    int rain_count = 0;
    int query_count = 0;
    int width = 0;
    if (scanf("%d %d %d", &rain_count, &query_count, &width) != 3) {
        return 0;
    }
    std::vector<int> difference(width + 1, 0);
    for (int index = 0; index < rain_count; ++index) {
        int left = 0;
        int right = 0;
        if (scanf("%d %d", &left, &right) != 2) {
            return 0;
        }
        ++difference[left];
        --difference[right + 1];
    }
    for (int index = 1; index < width; ++index) {
        difference[index] += difference[index - 1];
    }
    for (int index = 0; index < query_count; ++index) {
        int plant = 0;
        if (scanf("%d", &plant) != 1) {
            return 0;
        }
        printf("%d\n", difference[plant]);
    }
    return 0;
}
