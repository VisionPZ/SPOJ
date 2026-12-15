#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>

int main() {
  int pileCount;
  while (std::scanf("%d", &pileCount) == 1) {
    if (pileCount <= 0) continue;
    std::vector<long long> prefixes;
    prefixes.reserve(static_cast<std::size_t>(pileCount));
    long long running = 0;
    bool complete = true;
    for (int index = 0; index < pileCount; index++) {
      int current, target;
      if (std::scanf("%d %d", &current, &target) != 2) {
        complete = false;
        break;
      }
      running += static_cast<long long>(current) - target;
      prefixes.push_back(running);
    }
    if (!complete) return 0;
    std::nth_element(prefixes.begin(), prefixes.begin() + pileCount / 2,
                     prefixes.end());
    long long median = prefixes[static_cast<std::size_t>(pileCount / 2)];
    long long work = 0;
    for (long long value : prefixes) work += std::llabs(value - median);
    std::printf("%lld\n", work);
  }
  return 0;
}
