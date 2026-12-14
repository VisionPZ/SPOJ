#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<std::string> words(static_cast<size_t>(n));
  char buffer[16];
  for (int i = 0; i < n; i++) {
    if (std::scanf("%15s", buffer) != 1) return 0;
    words[static_cast<size_t>(i)] = buffer;
  }
  std::sort(words.begin(), words.end());
  std::vector<std::string> keys(static_cast<size_t>(n));
  for (int i = 0; i < n; i++) {
    const std::string& word = words[static_cast<size_t>(i)];
    keys[static_cast<size_t>(i)] = std::string(word.rbegin(), word.rend());
  }
  std::vector<std::string> ordered = keys;
  std::sort(ordered.begin(), ordered.end());
  std::vector<int> tree(static_cast<size_t>(n) + 1, 0);
  long long inversions = 0;
  for (int i = 0; i < n; i++) {
    int rank = static_cast<int>(
                   std::lower_bound(ordered.begin(), ordered.end(),
                                    keys[static_cast<size_t>(i)]) -
                   ordered.begin()) +
               1;
    int notGreater = 0;
    for (int j = rank; j > 0; j -= j & -j) notGreater += tree[static_cast<size_t>(j)];
    inversions += i - notGreater;
    for (int j = rank; j <= n; j += j & -j) tree[static_cast<size_t>(j)]++;
  }
  std::printf("%lld\n", inversions);
  return 0;
}
