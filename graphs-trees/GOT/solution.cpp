#include <algorithm>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

class FastInput {
 public:
  FastInput() : length(0), position(0) {}
  bool readInt(int &out) {
    while (true) {
      if (position == length) {
        length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
        position = 0;
        if (length == 0) return false;
      }
      if (buffer[position] > ' ') break;
      position++;
    }
    bool negative = false;
    if (buffer[position] == '-') {
      negative = true;
      position++;
    }
    int value = 0;
    while (true) {
      if (position == length) {
        length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
        position = 0;
        if (length == 0) break;
      }
      char digit = buffer[position];
      if (digit < '0' || digit > '9') break;
      value = value * 10 + (digit - '0');
      position++;
    }
    out = negative ? -value : value;
    return true;
  }

 private:
  char buffer[1 << 16];
  int length;
  int position;
};

int main() {
  FastInput input;
  int n, m;
  while (input.readInt(n) && input.readInt(m)) {
    std::vector<int> value(n + 1);
    for (int index = 1; index <= n; index++) {
      if (!input.readInt(value[index])) return 0;
    }
    std::vector<int> head(n + 1, -1);
    std::vector<int> destination(2 * (n > 1 ? n - 1 : 0));
    std::vector<int> nextEdge(2 * (n > 1 ? n - 1 : 0));
    int edgeCount = 0;
    for (int index = 0; index < n - 1; index++) {
      int u, v;
      if (!input.readInt(u) || !input.readInt(v)) return 0;
      destination[edgeCount] = v;
      nextEdge[edgeCount] = head[u];
      head[u] = edgeCount++;
      destination[edgeCount] = u;
      nextEdge[edgeCount] = head[v];
      head[v] = edgeCount++;
    }
    std::vector<int> parent(n + 1, 0);
    std::vector<int> depth(n + 1, 0);
    std::vector<int> tin(n + 1, 0);
    std::vector<int> subtree(n + 1, 1);
    std::vector<int> order(n);
    std::vector<int> stack;
    stack.reserve(n);
    stack.push_back(1);
    int timer = 0;
    while (!stack.empty()) {
      int u = stack.back();
      stack.pop_back();
      tin[u] = timer;
      order[timer] = u;
      timer++;
      for (int edge = head[u]; edge != -1; edge = nextEdge[edge]) {
        int v = destination[edge];
        if (v != parent[u]) {
          parent[v] = u;
          depth[v] = depth[u] + 1;
          stack.push_back(v);
        }
      }
    }
    for (int index = n - 1; index >= 1; index--) {
      int u = order[index];
      subtree[parent[u]] += subtree[u];
    }
    std::vector<int> tout(n + 1, 0);
    for (int u = 1; u <= n; u++) {
      tout[u] = tin[u] + subtree[u] - 1;
    }
    int levels = 1;
    while ((1 << levels) <= n) levels++;
    std::vector<std::vector<int>> ancestor(levels, std::vector<int>(n + 1, 0));
    for (int u = 1; u <= n; u++) ancestor[0][u] = parent[u];
    for (int level = 1; level < levels; level++) {
      for (int u = 1; u <= n; u++) {
        ancestor[level][u] = ancestor[level - 1][ancestor[level - 1][u]];
      }
    }
    auto lca = [&](int a, int b) {
      if (depth[a] < depth[b]) std::swap(a, b);
      int difference = depth[a] - depth[b];
      int step = 0;
      while (difference != 0) {
        if (difference & 1) a = ancestor[step][a];
        difference >>= 1;
        step++;
      }
      if (a == b) return a;
      for (int level = levels - 1; level >= 0; level--) {
        if (ancestor[level][a] != ancestor[level][b]) {
          a = ancestor[level][a];
          b = ancestor[level][b];
        }
      }
      return parent[a];
    };
    std::vector<std::vector<int>> starts(n + 1);
    std::vector<std::vector<int>> ends(n + 1);
    for (int index = 0; index < n; index++) {
      int u = order[index];
      int assigned = value[u];
      if (assigned >= 0 && assigned <= n) {
        starts[assigned].push_back(tin[u]);
        ends[assigned].push_back(tout[u]);
      }
    }
    for (int assigned = 0; assigned <= n; assigned++) {
      if (ends[assigned].size() > 1) {
        std::sort(ends[assigned].begin(), ends[assigned].end());
      }
    }
    std::string output;
    output.reserve(static_cast<std::size_t>(m) * 8 + 1);
    for (int query = 0; query < m; query++) {
      int a, b, c;
      if (!input.readInt(a) || !input.readInt(b) || !input.readInt(c)) return 0;
      bool found = false;
      if (c >= 0 && c <= n && !starts[c].empty()) {
        int common = lca(a, b);
        int above = parent[common];
        const std::vector<int> &rangeStarts = starts[c];
        const std::vector<int> &rangeEnds = ends[c];
        auto prefix = [&](int u) {
          int position = tin[u];
          return static_cast<int>(
                     std::upper_bound(rangeStarts.begin(), rangeStarts.end(), position) -
                     rangeStarts.begin()) -
                 static_cast<int>(std::lower_bound(rangeEnds.begin(), rangeEnds.end(), position) -
                                  rangeEnds.begin());
        };
        int count = prefix(a) + prefix(b) - prefix(common);
        if (above != 0) count -= prefix(above);
        found = count > 0;
      }
      output += found ? "Find\n" : "NotFind\n";
    }
    output += '\n';
    if (std::fwrite(output.data(), 1, output.size(), stdout) != output.size()) return 0;
  }
  return 0;
}
