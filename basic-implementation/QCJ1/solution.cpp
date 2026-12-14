#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

int main() {
  int rows;
  if (std::scanf("%d", &rows) != 1) return 0;
  std::vector<std::string> terrain;
  std::string line;
  std::getline(std::cin, line);
  while ((int)terrain.size() < rows && std::getline(std::cin, line)) {
    while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
    if (line.empty()) continue;
    terrain.push_back(line);
  }
  int height = (int)terrain.size();
  int width = 0;
  for (int r = 0; r < height; r++) {
    if ((int)terrain[r].size() > width) width = (int)terrain[r].size();
  }
  int stride = width + 2;
  int points = (height + 2) * stride;
  struct Edge {
    int a;
    int b;
  };
  std::vector<Edge> edges;
  std::vector<std::vector<int>> at(points);
  for (int r = 0; r < height; r++) {
    for (int c = 0; c < (int)terrain[r].size(); c++) {
      char ch = terrain[r][c];
      int a, b;
      if (ch == '/') {
        a = (r + 1) * stride + c;
        b = r * stride + c + 1;
      } else if (ch == '\\') {
        a = r * stride + c;
        b = (r + 1) * stride + c + 1;
      } else if (ch == '_') {
        a = (r + 1) * stride + c;
        b = (r + 1) * stride + c + 1;
      } else {
        continue;
      }
      int id = (int)edges.size();
      edges.push_back(Edge{a, b});
      at[a].push_back(id);
      at[b].push_back(id);
    }
  }
  int start = -1;
  for (int p = 0; p < points; p++) {
    if (at[p].size() != 1) continue;
    if (start < 0) {
      start = p;
      continue;
    }
    int r = p / stride, c = p % stride;
    int sr = start / stride, sc = start % stride;
    if (r > sr || (r == sr && c < sc)) start = p;
  }
  std::vector<char> steps;
  if (start >= 0) {
    std::vector<char> used(edges.size(), 0);
    int cur = start;
    int prevDr = 0, prevDc = 0;
    while (true) {
      int pick = -1;
      int pickDr = 0, pickDc = 0;
      for (int id : at[cur]) {
        if (used[id]) continue;
        int other = edges[id].a == cur ? edges[id].b : edges[id].a;
        int dr = other / stride - cur / stride;
        int dc = other % stride - cur % stride;
        bool straight = dr == prevDr && dc == prevDc;
        bool pickedStraight = pickDr == prevDr && pickDc == prevDc;
        if (pick < 0 || (straight && !pickedStraight)) {
          pick = id;
          pickDr = dr;
          pickDc = dc;
        }
      }
      if (pick < 0) break;
      used[pick] = 1;
      int other = edges[pick].a == cur ? edges[pick].b : edges[pick].a;
      int dr = other / stride - cur / stride;
      int dc = other % stride - cur % stride;
      steps.push_back(dr < 0 ? 'U' : dr > 0 ? 'D' : 'W');
      prevDr = dr;
      prevDc = dc;
      cur = other;
    }
  }
  std::printf("Total Walk Distance = %d\n", (int)steps.size());
  for (int i = 0; i < (int)steps.size();) {
    int j = i;
    while (j < (int)steps.size() && steps[j] == steps[i]) j++;
    const char *name = steps[i] == 'U' ? "Up" : steps[i] == 'D' ? "Down" : "Walk";
    std::printf("%s %d steps\n", name, j - i);
    i = j;
  }
  return 0;
}
