#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  const long long modulus = 100000000LL;
  int classCount;
  while (std::scanf("%d", &classCount) == 1 && classCount != -1) {
    std::vector<std::pair<long long, long long>> classes(
        static_cast<std::size_t>(classCount));
    for (int index = 0; index < classCount; index++) {
      long long start;
      long long end;
      if (std::scanf("%lld %lld", &start, &end) != 2) return 0;
      classes[index] = std::make_pair(start, end);
    }
    std::sort(classes.begin(), classes.end(),
              [](const std::pair<long long, long long>& left,
                 const std::pair<long long, long long>& right) {
                return left.second < right.second;
              });
    std::vector<long long> ends(static_cast<std::size_t>(classCount));
    for (int index = 0; index < classCount; index++) {
      ends[index] = classes[index].second;
    }
    std::vector<long long> counts(static_cast<std::size_t>(classCount) + 1, 1);
    for (int index = 1; index <= classCount; index++) {
      const long long start = classes[index - 1].first;
      const long long compatible =
          std::upper_bound(ends.begin(), ends.end(), start) - ends.begin();
      counts[index] = (counts[index - 1] + counts[compatible]) % modulus;
    }
    const long long answer = (counts[classCount] - 1 + modulus) % modulus;
    std::printf("%08lld\n", answer);
  }
  return 0;
}
