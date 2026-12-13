#include <cstdio>
#include <vector>

int main() {
  std::vector<char> input;
  char chunk[1 << 16];
  size_t received = 0;
  while ((received = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
    input.insert(input.end(), chunk, chunk + received);
  }
  size_t position = 0;
  auto nextValue = [&input, &position]() -> int {
    while (position < input.size() && input[position] <= ' ') position++;
    int value = 0;
    while (position < input.size() && input[position] >= '0' &&
           input[position] <= '9') {
      value = value * 10 + (input[position] - '0');
      position++;
    }
    return value;
  };
  const int testCount = nextValue();
  for (int test = 0; test < testCount; test++) {
    const int nodeCount = nextValue();
    if (nodeCount < 1) return 0;
    std::vector<std::vector<int>> adjacency(static_cast<size_t>(nodeCount));
    for (int edge = 0; edge + 1 < nodeCount; edge++) {
      const int first = nextValue();
      const int second = nextValue();
      if (first < 0 || first >= nodeCount || second < 0 ||
          second >= nodeCount) {
        return 0;
      }
      adjacency[static_cast<size_t>(first)].push_back(second);
      adjacency[static_cast<size_t>(second)].push_back(first);
    }
    std::vector<int> parent(static_cast<size_t>(nodeCount), -1);
    std::vector<int> order;
    order.reserve(static_cast<size_t>(nodeCount));
    parent[0] = -2;
    order.push_back(0);
    for (size_t index = 0; index < order.size(); index++) {
      const int node = order[index];
      for (const int neighbour : adjacency[static_cast<size_t>(node)]) {
        if (parent[static_cast<size_t>(neighbour)] == -1) {
          parent[static_cast<size_t>(neighbour)] = node;
          order.push_back(neighbour);
        }
      }
    }
    std::vector<long long> length(static_cast<size_t>(nodeCount), 1);
    long long total = 0;
    for (size_t index = order.size(); index-- > 0;) {
      const int node = order[index];
      total += length[static_cast<size_t>(node)];
      const int ancestor = parent[static_cast<size_t>(node)];
      if (ancestor >= 0) {
        length[static_cast<size_t>(ancestor)] +=
            length[static_cast<size_t>(node)] + 1;
      }
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
