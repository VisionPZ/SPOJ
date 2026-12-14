#include <cstdint>
#include <cstdio>
#include <set>

int side;
char map[8][9];
std::set<std::uint64_t> octaves;

void walk(int row, int column, int depth, std::uint64_t mask) {
  if (depth == 8) {
    octaves.insert(mask);
    return;
  }
  static const int dr[4] = {-1, 1, 0, 0};
  static const int dc[4] = {0, 0, -1, 1};
  for (int move = 0; move < 4; move++) {
    int nextRow = row + dr[move];
    int nextColumn = column + dc[move];
    if (nextRow < 0 || nextRow >= side || nextColumn < 0 || nextColumn >= side) continue;
    if (map[nextRow][nextColumn] != 'X') continue;
    std::uint64_t bit = std::uint64_t(1) << (nextRow * 8 + nextColumn);
    if ((mask & bit) != 0) continue;
    walk(nextRow, nextColumn, depth + 1, mask | bit);
  }
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    if (std::scanf("%d", &side) != 1) return 0;
    for (int row = 0; row < side; row++) {
      if (std::scanf("%8s", map[row]) != 1) return 0;
    }
    octaves.clear();
    for (int row = 0; row < side; row++) {
      for (int column = 0; column < side; column++) {
        if (map[row][column] != 'X') continue;
        walk(row, column, 1, std::uint64_t(1) << (row * 8 + column));
      }
    }
    std::printf("%d\n", static_cast<int>(octaves.size()));
  }
  return 0;
}
