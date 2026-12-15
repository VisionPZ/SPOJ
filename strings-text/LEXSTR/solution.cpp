#include <algorithm>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <string>
#include <vector>

class Dsu {
 public:
  explicit Dsu(int size) : parent_(static_cast<std::size_t>(size)) {
    std::iota(parent_.begin(), parent_.end(), 0);
  }

  int find(int node) {
    int root = node;
    while (parent_[root] != root) root = parent_[root];
    while (parent_[node] != root) {
      const int next = parent_[node];
      parent_[node] = root;
      node = next;
    }
    return root;
  }

  void unite(int first, int second) {
    first = find(first);
    second = find(second);
    if (first != second) parent_[first] = second;
  }

 private:
  std::vector<int> parent_;
};

int main() {
  static char inputBuffer[1 << 20];
  if (std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer) != 0) return 0;
  int testCount = 0;
  if (std::scanf("%d", &testCount) != 1) return 0;
  static char text[1000005];
  while (testCount-- > 0) {
    if (std::scanf("%1000000s", text) != 1) return 0;
    const int length = static_cast<int>(std::strlen(text));
    int pairCount = 0;
    if (std::scanf("%d", &pairCount) != 1) return 0;
    Dsu groups(length);
    for (int index = 0; index < pairCount; index++) {
      int first = 0;
      int second = 0;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      if (first >= 0 && first < length && second >= 0 && second < length) {
        groups.unite(first, second);
      }
    }
    std::vector<int> rootOf(static_cast<std::size_t>(length));
    std::vector<int> offsets(static_cast<std::size_t>(length) + 1, 0);
    for (int position = 0; position < length; position++) {
      const int root = groups.find(position);
      rootOf[position] = root;
      offsets[root + 1]++;
    }
    for (int root = 0; root < length; root++) offsets[root + 1] += offsets[root];
    std::vector<int> cursor(offsets.begin(), offsets.end() - 1);
    std::vector<int> ordered(static_cast<std::size_t>(length));
    for (int position = 0; position < length; position++) {
      ordered[cursor[rootOf[position]]++] = position;
    }
    for (int root = 0; root < length; root++) {
      const int begin = offsets[root];
      const int end = offsets[root + 1];
      if (end - begin < 2) continue;
      std::string chars;
      chars.reserve(static_cast<std::size_t>(end - begin));
      for (int index = begin; index < end; index++) chars.push_back(text[ordered[index]]);
      std::sort(chars.begin(), chars.end());
      for (int index = begin; index < end; index++) {
        text[ordered[index]] = chars[static_cast<std::size_t>(index - begin)];
      }
    }
    std::printf("%s\n", text);
  }
  return 0;
}
