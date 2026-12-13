#include <cstdio>
#include <set>
#include <utility>
#include <vector>

class DisjointSet {
 public:
  explicit DisjointSet(int capacity) : parent_(capacity + 1), size_(capacity + 1, 1) {
    for (int index = 0; index <= capacity; index++) parent_[index] = index;
  }

  int find(int node) {
    while (parent_[node] != node) {
      parent_[node] = parent_[parent_[node]];
      node = parent_[node];
    }
    return node;
  }

  int size(int root) const { return size_[root]; }

  void attach(int root, int child) {
    parent_[child] = root;
    size_[root] += size_[child];
  }

 private:
  std::vector<int> parent_;
  std::vector<int> size_;
};

int main() {
  int survivors = 0;
  int queries = 0;
  if (scanf("%d %d", &survivors, &queries) != 2) return 0;
  DisjointSet groups(survivors);
  std::multiset<int> sizes;
  for (int index = 0; index < survivors; index++) sizes.insert(1);
  for (int query = 0; query < queries; query++) {
    int first = 0;
    int second = 0;
    if (scanf("%d %d", &first, &second) != 2) return 0;
    int firstRoot = groups.find(first);
    int secondRoot = groups.find(second);
    if (firstRoot != secondRoot) {
      int firstSize = groups.size(firstRoot);
      int secondSize = groups.size(secondRoot);
      sizes.erase(sizes.find(firstSize));
      sizes.erase(sizes.find(secondSize));
      sizes.insert(firstSize + secondSize);
      if (firstSize < secondSize) std::swap(firstRoot, secondRoot);
      groups.attach(firstRoot, secondRoot);
    }
    printf("%d\n", *sizes.rbegin() - *sizes.begin());
  }
  return 0;
}
