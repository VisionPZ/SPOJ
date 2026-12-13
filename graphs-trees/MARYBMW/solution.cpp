#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

class FastInput {
 public:
  bool nextLong(long long &value) {
    int c = read();
    while (c != -1 && c != '-' && (c < '0' || c > '9')) {
      c = read();
    }
    if (c == -1) {
      return false;
    }
    bool negative = c == '-';
    if (negative) {
      c = read();
    }
    long long result = 0;
    while (c >= '0' && c <= '9') {
      result = result * 10 + (c - '0');
      c = read();
    }
    value = negative ? -result : result;
    return true;
  }

 private:
  static const int kBufferSize = 1 << 16;

  int read() {
    if (position_ == length_) {
      length_ = static_cast<int>(std::fread(buffer_, 1, kBufferSize, stdin));
      position_ = 0;
      if (length_ == 0) {
        return -1;
      }
    }
    return static_cast<unsigned char>(buffer_[position_++]);
  }

  char buffer_[kBufferSize];
  int length_ = 0;
  int position_ = 0;
};

struct Edge {
  long long speed;
  int first;
  int second;
};

class Dsu {
 public:
  explicit Dsu(int count) : parent_(count + 1), size_(count + 1, 1) {
    for (int node = 0; node <= count; ++node) {
      parent_[node] = node;
    }
  }

  int find(int node) {
    while (parent_[node] != node) {
      parent_[node] = parent_[parent_[node]];
      node = parent_[node];
    }
    return node;
  }

  void unite(int first, int second) {
    first = find(first);
    second = find(second);
    if (first == second) {
      return;
    }
    if (size_[first] < size_[second]) {
      std::swap(first, second);
    }
    parent_[second] = first;
    size_[first] += size_[second];
  }

 private:
  std::vector<int> parent_;
  std::vector<int> size_;
};

int main() {
  FastInput input;
  long long testCount = 0;
  if (!input.nextLong(testCount)) {
    return 0;
  }
  std::vector<Edge> edges;
  for (long long test = 0; test < testCount; ++test) {
    long long nodeCount = 0;
    long long edgeCount = 0;
    if (!input.nextLong(nodeCount) || !input.nextLong(edgeCount)) {
      return 0;
    }
    edges.clear();
    edges.reserve(static_cast<std::size_t>(edgeCount));
    for (long long index = 0; index < edgeCount; ++index) {
      long long first = 0;
      long long second = 0;
      long long speed = 0;
      if (!input.nextLong(first) || !input.nextLong(second) ||
          !input.nextLong(speed)) {
        return 0;
      }
      edges.push_back(
          Edge{speed, static_cast<int>(first), static_cast<int>(second)});
    }
    std::sort(edges.begin(), edges.end(),
              [](const Edge &left, const Edge &right) {
                return left.speed > right.speed;
              });
    Dsu dsu(static_cast<int>(nodeCount));
    long long answer = -1;
    for (const Edge &edge : edges) {
      dsu.unite(edge.first, edge.second);
      if (dsu.find(1) == dsu.find(static_cast<int>(nodeCount))) {
        answer = edge.speed;
        break;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
