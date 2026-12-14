#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n;
  while (std::scanf("%d", &n) == 1 && n >= 2) {
    std::vector<int> scores(n);
    for (int i = 0; i < n; i++) {
      if (std::scanf("%d", &scores[i]) != 1) return 0;
    }
    std::sort(scores.begin(), scores.end(), [](int left, int right) {
      return left > right;
    });
    std::vector<int> gaps;
    long long total = 0;
    for (int i = 0; i + 1 < n; i += 2) {
      gaps.push_back(scores[i] - scores[i + 1]);
      total += gaps.back();
    }
    if (total == 0) {
      std::printf("-1\n");
      continue;
    }
    std::sort(gaps.begin(), gaps.end(), [](int left, int right) {
      return left > right;
    });
    long long prefix = 0;
    int kept = 0;
    while (2 * prefix <= total) {
      prefix += gaps[kept];
      kept++;
    }
    std::printf("%d\n", static_cast<int>(gaps.size()) - kept);
  }
  return 0;
}
