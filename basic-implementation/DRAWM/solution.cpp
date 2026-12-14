#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int columns;
  while (std::scanf("%d", &columns) == 1 && columns != -1) {
    std::vector<int> heights(static_cast<std::size_t>(columns) + 1);
    for (int index = 0; index <= columns; ++index) {
      if (std::scanf("%d", &heights[static_cast<std::size_t>(index)]) != 1) {
        return 0;
      }
    }
    const int highest = *std::max_element(heights.begin(), heights.end());
    std::vector<std::string> rows(
        static_cast<std::size_t>(highest) + 1,
        std::string(static_cast<std::size_t>(columns), ' '));
    for (int index = 0; index < columns; ++index) {
      const int left = heights[static_cast<std::size_t>(index)];
      const int right = heights[static_cast<std::size_t>(index) + 1];
      const char glyph = left == right ? '_' : (right > left ? '/' : '\\');
      rows[static_cast<std::size_t>(std::min(left, right))]
          [static_cast<std::size_t>(index)] = glyph;
    }
    for (int level = highest; level >= 0; --level) {
      const std::string &row = rows[static_cast<std::size_t>(level)];
      const std::size_t end = row.find_last_not_of(' ');
      if (end == std::string::npos) {
        continue;
      }
      std::printf("%s\n", row.substr(0, end + 1).c_str());
    }
    std::printf("***\n");
  }
  return 0;
}
