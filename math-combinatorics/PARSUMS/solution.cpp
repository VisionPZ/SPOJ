#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n;
  while (std::scanf("%d", &n) == 1 && n > 0) {
    std::vector<long long> prefix(static_cast<size_t>(n) + 1);
    prefix[0] = 0;
    bool complete = true;
    for (int i = 0; i < n; i++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) {
        complete = false;
        break;
      }
      prefix[i + 1] = prefix[i] + value;
    }
    if (!complete) return 0;
    long long total = prefix[n];
    if (total < 0) {
      std::printf("0\n");
      continue;
    }
    std::vector<long long> suffix(static_cast<size_t>(n) + 1);
    suffix[n] = prefix[n];
    for (int i = n - 1; i >= 0; i--) {
      suffix[i] = std::min(suffix[i + 1], prefix[i]);
    }
    int answer = 0;
    long long prefixMin = 0;
    bool hasPrefix = false;
    for (int k = 0; k < n; k++) {
      if (k > 0) {
        prefixMin = hasPrefix ? std::min(prefixMin, prefix[k]) : prefix[k];
        hasPrefix = true;
      }
      if (prefix[k] <= suffix[k + 1] &&
          (!hasPrefix || prefix[k] <= prefixMin + total)) {
        answer++;
      }
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
