#include <algorithm>
#include <cstdio>
#include <unordered_map>
#include <vector>

struct Point {
  int x;
  int y;
  int score;
};

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int pointCount;
    if (std::scanf("%d", &pointCount) != 1) return 0;
    std::vector<Point> points(pointCount);
    std::unordered_map<long long, int> indexOf;
    indexOf.reserve(pointCount * 2);
    for (int index = 0; index < pointCount; index++) {
      if (std::scanf("%d %d %d", &points[index].x, &points[index].y,
                     &points[index].score) != 3) return 0;
      indexOf[static_cast<long long>(points[index].x) * 4000003 + points[index].y] = index;
    }
    std::vector<std::vector<int>> neighbors(pointCount);
    static const int dx[4] = {0, 0, 1, -1};
    static const int dy[4] = {1, -1, 0, 0};
    for (int index = 0; index < pointCount; index++) {
      for (int direction = 0; direction < 4; direction++) {
        const long long key = static_cast<long long>(points[index].x + dx[direction]) * 4000003 +
                              (points[index].y + dy[direction]);
        const auto found = indexOf.find(key);
        if (found != indexOf.end()) neighbors[index].push_back(found->second);
      }
    }
    std::vector<int> order;
    order.reserve(pointCount);
    std::vector<int> parent(pointCount, -1);
    std::vector<char> visited(pointCount, 0);
    for (int root = 0; root < pointCount; root++) {
      if (visited[root]) continue;
      const int start = static_cast<int>(order.size());
      order.push_back(root);
      visited[root] = 1;
      for (int position = start; position < static_cast<int>(order.size()); position++) {
        const int node = order[position];
        for (const int next : neighbors[node]) {
          if (visited[next]) continue;
          visited[next] = 1;
          parent[next] = node;
          order.push_back(next);
        }
      }
    }
    std::vector<int> best(pointCount);
    int answer = -1000000000;
    for (int position = static_cast<int>(order.size()) - 1; position >= 0; position--) {
      const int node = order[position];
      int value = points[node].score;
      for (const int next : neighbors[node]) {
        if (parent[next] == node && best[next] > 0) value += best[next];
      }
      best[node] = value;
      answer = std::max(answer, value);
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
