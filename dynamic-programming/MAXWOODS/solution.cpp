#include <algorithm>
#include <cstdio>

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) return 0;
    static char grid[200][201];
    static int previous[200];
    static int current[200];
    while (tests-- > 0) {
        int rows;
        int columns;
        if (scanf("%d %d", &rows, &columns) != 2) return 0;
        for (int row = 0; row < rows; ++row) {
            if (scanf("%200s", grid[row]) != 1) return 0;
        }
        const int unreachable = -1000000000;
        for (int column = 0; column < columns; ++column) previous[column] = unreachable;
        previous[0] = 0;
        int best = 0;
        for (int row = 0; row < rows; ++row) {
            for (int column = 0; column < columns; ++column) current[column] = unreachable;
            if (row % 2 == 0) {
                for (int column = 0; column < columns; ++column) {
                    if (grid[row][column] == '#') continue;
                    int reached = previous[column];
                    if (column > 0) reached = std::max(reached, current[column - 1]);
                    if (reached == unreachable) continue;
                    current[column] = reached + (grid[row][column] == 'T' ? 1 : 0);
                    best = std::max(best, current[column]);
                }
            } else {
                for (int column = columns - 1; column >= 0; --column) {
                    if (grid[row][column] == '#') continue;
                    int reached = previous[column];
                    if (column + 1 < columns) reached = std::max(reached, current[column + 1]);
                    if (reached == unreachable) continue;
                    current[column] = reached + (grid[row][column] == 'T' ? 1 : 0);
                    best = std::max(best, current[column]);
                }
            }
            for (int column = 0; column < columns; ++column) previous[column] = current[column];
        }
        printf("%d\n", best);
    }
    return 0;
}
