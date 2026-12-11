#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
    int height;
    int width;
    int case_no = 0;
    while (scanf("%d %d", &height, &width) == 2) {
        if (height == 0 && width == 0) {
            break;
        }
        std::vector<std::string> grid(static_cast<size_t>(height));
        for (int i = 0; i < height; ++i) {
            char row[64];
            if (scanf("%63s", row) != 1) {
                return 0;
            }
            grid[static_cast<size_t>(i)] = row;
        }
        std::vector<std::vector<int>> best(static_cast<size_t>(height),
                                          std::vector<int>(static_cast<size_t>(width), 0));
        for (char letter = 'Z'; letter >= 'A'; --letter) {
            for (int i = 0; i < height; ++i) {
                for (int j = 0; j < width; ++j) {
                    if (grid[static_cast<size_t>(i)][static_cast<size_t>(j)] != letter) {
                        continue;
                    }
                    int value = 1;
                    for (int di = -1; di <= 1; ++di) {
                        for (int dj = -1; dj <= 1; ++dj) {
                            if (di == 0 && dj == 0) {
                                continue;
                            }
                            int ni = i + di;
                            int nj = j + dj;
                            if (ni < 0 || ni >= height || nj < 0 || nj >= width) {
                                continue;
                            }
                            if (grid[static_cast<size_t>(ni)][static_cast<size_t>(nj)] ==
                                static_cast<char>(letter + 1)) {
                                value = std::max(value, 1 + best[static_cast<size_t>(ni)]
                                                                    [static_cast<size_t>(nj)]);
                            }
                        }
                    }
                    best[static_cast<size_t>(i)][static_cast<size_t>(j)] = value;
                }
            }
        }
        int answer = 0;
        for (int i = 0; i < height; ++i) {
            for (int j = 0; j < width; ++j) {
                if (grid[static_cast<size_t>(i)][static_cast<size_t>(j)] == 'A') {
                    answer = std::max(answer, best[static_cast<size_t>(i)][static_cast<size_t>(j)]);
                }
            }
        }
        printf("Case %d: %d\n", ++case_no, answer);
    }
    return 0;
}
