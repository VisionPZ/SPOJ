#include <algorithm>
#include <climits>
#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int rows, cols;
    if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
    std::vector<std::vector<char>> grid(rows, std::vector<char>(cols));
    for (int r = 0; r < rows; r++) {
      char buffer[64];
      if (std::scanf("%63s", buffer) != 1) return 0;
      for (int c = 0; c < cols; c++) grid[r][c] = buffer[c];
    }

    int startRow = -1, startCol = -1;
    std::vector<std::pair<int, int>> buildings;
    for (int r = 0; r < rows; r++) {
      for (int c = 0; c < cols; c++) {
        if (grid[r][c] == 'X') {
          startRow = r;
          startCol = c;
        } else if (grid[r][c] == '$') {
          buildings.push_back({r, c});
        }
      }
    }

    const int INF = INT_MAX / 4;
    std::vector<std::vector<int>> dist(rows, std::vector<int>(cols, INF));
    using State = std::pair<int, std::pair<int, int>>;
    std::priority_queue<State, std::vector<State>, std::greater<State>> queue;
    if (startRow >= 0) {
      dist[startRow][startCol] = 0;
      queue.push({0, {startRow, startCol}});
    }
    const int dr[4] = {1, -1, 0, 0};
    const int dc[4] = {0, 0, 1, -1};
    while (!queue.empty()) {
      State current = queue.top();
      queue.pop();
      int d = current.first;
      int r = current.second.first;
      int c = current.second.second;
      if (d != dist[r][c]) continue;
      for (int direction = 0; direction < 4; direction++) {
        int nr = r + dr[direction];
        int nc = c + dc[direction];
        if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
        char from = grid[r][c];
        char to = grid[nr][nc];
        int weight;
        if (from == 'X' || from == '$' || to == 'X' || to == '$') {
          weight = 2;
        } else {
          int difference = std::abs(from - to);
          if (difference > 1) continue;
          weight = difference == 0 ? 1 : 3;
        }
        int candidate = d + weight;
        if (candidate < dist[nr][nc]) {
          dist[nr][nc] = candidate;
          queue.push({candidate, {nr, nc}});
        }
      }
    }

    int count = static_cast<int>(buildings.size());
    if (count == 0) {
      std::printf("0\n");
      continue;
    }
    std::vector<int> distance(count);
    bool reachable = true;
    for (int index = 0; index < count; index++) {
      int value = dist[buildings[index].first][buildings[index].second];
      if (value >= INF) {
        reachable = false;
        break;
      }
      distance[index] = value;
    }
    if (!reachable) {
      std::printf("-1\n");
      continue;
    }

    int total = 1 << count;
    std::vector<int> sum(total), maximum(total);
    sum[0] = 0;
    maximum[0] = 0;
    for (int mask = 1; mask < total; mask++) {
      int low = mask & -mask;
      int bit = __builtin_ctz(static_cast<unsigned>(low));
      int previous = mask ^ low;
      sum[mask] = sum[previous] + distance[bit];
      maximum[mask] = std::max(maximum[previous], distance[bit]);
    }
    int full = total - 1;
    int best = INT_MAX;
    for (int mask = 0; mask < total; mask++) {
      int other = full ^ mask;
      int first = mask ? 2 * sum[mask] - maximum[mask] : 0;
      int second = other ? 2 * sum[other] - maximum[other] : 0;
      best = std::min(best, std::max(first, second));
    }
    std::printf("%d\n", best);
  }
  return 0;
}
