#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int rowCount;
  int columnCount;
  if (std::scanf("%d %d", &rowCount, &columnCount) != 2) return 0;
  std::vector<std::string> rows(rowCount);
  for (int rowIndex = 0; rowIndex < rowCount; rowIndex++) {
    char buffer[1002];
    if (std::scanf("%1000s", buffer) != 1) return 0;
    rows[rowIndex] = buffer;
    if (static_cast<int>(rows[rowIndex].size()) != columnCount) return 0;
  }
  std::vector<std::string> columns(columnCount);
  for (int columnIndex = 0; columnIndex < columnCount; columnIndex++) {
    columns[columnIndex].reserve(rowCount);
    for (int rowIndex = rowCount - 1; rowIndex >= 0; rowIndex--) {
      columns[columnIndex].push_back(rows[rowIndex][columnIndex]);
    }
  }
  std::sort(columns.begin(), columns.end());
  int longestSharedSuffix = 0;
  for (int columnIndex = 1; columnIndex < columnCount; columnIndex++) {
    int shared = 0;
    const std::string &previous = columns[columnIndex - 1];
    const std::string &current = columns[columnIndex];
    while (shared < rowCount && previous[shared] == current[shared]) shared++;
    longestSharedSuffix = std::max(longestSharedSuffix, shared);
  }
  std::printf("%d\n", rowCount - longestSharedSuffix - 1);
  return 0;
}
