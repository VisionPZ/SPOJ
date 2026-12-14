#include <cstdio>
#include <vector>

class Input {
 public:
  Input() : position_(0), length_(0) {}
  int nextInt() {
    int c = read();
    while (c < '0' || c > '9') {
      if (c == -1) return -1;
      c = read();
    }
    int value = 0;
    while (c >= '0' && c <= '9') {
      value = value * 10 + (c - '0');
      c = read();
    }
    return value;
  }

 private:
  int read() {
    if (position_ == length_) {
      length_ = static_cast<int>(std::fread(buffer_, 1, sizeof(buffer_), stdin));
      position_ = 0;
      if (length_ == 0) return -1;
    }
    return static_cast<unsigned char>(buffer_[position_++]);
  }
  char buffer_[1 << 16];
  int position_;
  int length_;
};

int main() {
  Input input;
  int n = input.nextInt();
  int m = input.nextInt();
  if (n < 0 || m < 0) return 0;
  std::vector<int> head(n + 1, -1);
  std::vector<int> nextEdge(2 * m);
  std::vector<int> target(2 * m);
  std::vector<int> edgeIndex(2 * m);
  for (int i = 0; i < m; ++i) {
    int a = input.nextInt();
    int b = input.nextInt();
    target[2 * i] = b;
    edgeIndex[2 * i] = i;
    nextEdge[2 * i] = head[a];
    head[a] = 2 * i;
    target[2 * i + 1] = a;
    edgeIndex[2 * i + 1] = i;
    nextEdge[2 * i + 1] = head[b];
    head[b] = 2 * i + 1;
  }
  std::vector<int> disc(n + 1, 0);
  std::vector<int> low(n + 1, 0);
  std::vector<int> parent(n + 1, 0);
  std::vector<int> parentEdge(n + 1, -1);
  std::vector<int> size(n + 1, 1);
  std::vector<int> nextIndex(head);
  std::vector<long long> separatedSize(n + 1, 0);
  std::vector<long long> separatedPairs(n + 1, 0);
  std::vector<int> stack;
  stack.reserve(n);
  int timer = 0;
  for (int root = 1; root <= n; ++root) {
    if (disc[root] != 0) continue;
    disc[root] = low[root] = ++timer;
    stack.push_back(root);
    while (!stack.empty()) {
      int v = stack.back();
      int e = nextIndex[v];
      if (e != -1) {
        nextIndex[v] = nextEdge[e];
        if (edgeIndex[e] == parentEdge[v]) continue;
        int u = target[e];
        if (disc[u] == 0) {
          parent[u] = v;
          parentEdge[u] = edgeIndex[e];
          disc[u] = low[u] = ++timer;
          stack.push_back(u);
        } else if (disc[u] < low[v]) {
          low[v] = disc[u];
        }
      } else {
        stack.pop_back();
        int p = parent[v];
        if (p != 0) {
          if (low[v] < low[p]) low[p] = low[v];
          size[p] += size[v];
          if (low[v] >= disc[p]) {
            separatedSize[p] += size[v];
            separatedPairs[p] += static_cast<long long>(size[v]) * (size[v] - 1);
          }
        }
      }
    }
  }
  long long total = static_cast<long long>(n) * (n - 1);
  for (int v = 1; v <= n; ++v) {
    long long rest = n - 1 - separatedSize[v];
    long long answer = total - separatedPairs[v] - rest * (rest - 1);
    std::printf("%lld\n", answer);
  }
  return 0;
}
