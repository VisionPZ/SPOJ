#include <cstddef>
#include <cstdio>
#include <iterator>
#include <set>
#include <string>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::set<int> present;
  std::vector<int> depth(n + 1, 0);
  long long counter = 0;
  std::string out;
  out.reserve(static_cast<std::size_t>(n) * 12);
  for (int i = 0; i < n; i++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    if (!present.empty()) {
      std::set<int>::iterator it = present.lower_bound(value);
      int parent;
      if (it == present.end()) {
        parent = *std::prev(it);
      } else if (it == present.begin()) {
        parent = *it;
      } else {
        int next = *it;
        int previous = *std::prev(it);
        parent = depth[next] > depth[previous] ? next : previous;
      }
      depth[value] = depth[parent] + 1;
      counter += depth[value];
    }
    present.insert(value);
    out += std::to_string(counter);
    out += '\n';
  }
  std::fwrite(out.data(), 1, out.size(), stdout);
  return 0;
}
