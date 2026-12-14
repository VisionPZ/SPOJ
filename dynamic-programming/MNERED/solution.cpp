#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    int side = 0;
    int cubeCount = 0;
    if (std::scanf("%d %d", &side, &cubeCount) != 2) {
        return 0;
    }
    std::vector<std::vector<int>> occupied(side + 1, std::vector<int>(side + 1, 0));
    for (int cube = 0; cube < cubeCount; ++cube) {
        int row = 0;
        int column = 0;
        if (std::scanf("%d %d", &row, &column) != 2) {
            return 0;
        }
        occupied[row][column] = 1;
    }
    std::vector<std::vector<int>> prefix(side + 1, std::vector<int>(side + 1, 0));
    for (int row = 1; row <= side; ++row) {
        for (int column = 1; column <= side; ++column) {
            prefix[row][column] = occupied[row][column] + prefix[row - 1][column]
                + prefix[row][column - 1] - prefix[row - 1][column - 1];
        }
    }
    int answer = cubeCount;
    for (int height = 1; height <= side; ++height) {
        if (cubeCount % height != 0) {
            continue;
        }
        int width = cubeCount / height;
        if (width > side) {
            continue;
        }
        int bestStays = 0;
        for (int top = 0; top + height <= side; ++top) {
            for (int left = 0; left + width <= side; ++left) {
                int inside = prefix[top + height][left + width] - prefix[top][left + width]
                    - prefix[top + height][left] + prefix[top][left];
                bestStays = std::max(bestStays, inside);
            }
        }
        answer = std::min(answer, cubeCount - bestStays);
    }
    std::printf("%d\n", answer);
    return 0;
}
