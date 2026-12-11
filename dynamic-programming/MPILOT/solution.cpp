#include <cstdio>
#include <functional>
#include <queue>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<long long> captain(n);
  std::vector<long long> assistant(n);
  long long total = 0;
  for (int i = 0; i < n; i++) {
    if (std::scanf("%lld %lld", &captain[i], &assistant[i]) != 2) return 0;
    total += captain[i];
  }
  std::priority_queue<long long, std::vector<long long>, std::greater<long long>>
      gains;
  long long saved = 0;
  for (int m = 1; m <= n; m++) {
    const int i = n - m;
    const long long gain = captain[i] - assistant[i];
    gains.push(gain);
    saved += gain;
    if (static_cast<int>(gains.size()) > m / 2) {
      saved -= gains.top();
      gains.pop();
    }
  }
  std::printf("%lld\n", total - saved);
  return 0;
}
