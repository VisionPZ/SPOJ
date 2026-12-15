#include <climits>
#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int rows = 0;
    int cols = 0;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    for (int cell = 0; cell < rows * cols; cell++) {
      char kind = 0;
      if (std::scanf(" %c", &kind) != 1) return 0;
    }
    std::vector<std::vector<int>> openTime(rows, std::vector<int>(cols, 0));
    for (int row = 0; row < rows; row++) {
      for (int col = 0; col < cols; col++) {
        if (std::scanf("%d", &openTime[row][col]) != 1) return 0;
      }
    }
    int startX = 0;
    int startY = 0;
    int targetX = 0;
    int targetY = 0;
    if (std::scanf("%d %d", &startX, &startY) != 2) return 0;
    if (std::scanf("%d %d", &targetX, &targetY) != 2) return 0;
    std::vector<std::vector<int>> dist(rows, std::vector<int>(cols, INT_MAX));
    using State = std::pair<int, int>;
    std::priority_queue<State, std::vector<State>, std::greater<State>> pending;
    dist[startX][startY] = 0;
    pending.push(State(0, startX * cols + startY));
    const int stepRow[4] = {-1, 1, 0, 0};
    const int stepCol[4] = {0, 0, -1, 1};
    while (!pending.empty()) {
      State current = pending.top();
      pending.pop();
      int arrival = current.first;
      int row = current.second / cols;
      int col = current.second % cols;
      if (arrival != dist[row][col]) continue;
      if (row == targetX && col == targetY) break;
      for (int direction = 0; direction < 4; direction++) {
        int nextRow = row + stepRow[direction];
        int nextCol = col + stepCol[direction];
        if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) {
          continue;
        }
        int nextArrival = arrival + 1;
        if (nextArrival < openTime[nextRow][nextCol]) {
          nextArrival = openTime[nextRow][nextCol];
        }
        if (nextArrival < dist[nextRow][nextCol]) {
          dist[nextRow][nextCol] = nextArrival;
          pending.push(State(nextArrival, nextRow * cols + nextCol));
        }
      }
    }
    std::printf("%d\n", dist[targetX][targetY]);
  }
  return 0;
}
