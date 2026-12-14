#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <vector>

int main() {
  int parrotCount = 0;
  if (std::scanf("%d", &parrotCount) != 1) return 0;
  std::vector<int> weights(static_cast<std::size_t>(parrotCount));
  int totalWeight = 0;
  int commonDivisor = 0;
  for (int index = 0; index < parrotCount; index++) {
    int weight = 0;
    if (std::scanf("%d", &weight) != 1) return 0;
    weights[static_cast<std::size_t>(index)] = weight;
    totalWeight += weight;
    commonDivisor = std::gcd(commonDivisor, weight);
  }
  if (totalWeight == 0) {
    std::printf("0\n");
    return 0;
  }
  for (int &weight : weights) weight /= commonDivisor;
  const int scaledTotal = totalWeight / commonDivisor;
  std::sort(weights.begin(), weights.end());
  const int wordCount = scaledTotal / 64 + 2;
  std::vector<std::uint64_t> reachable(static_cast<std::size_t>(wordCount), 0);
  reachable[0] = 1;
  int limit = 0;
  int start = 0;
  while (start < parrotCount) {
    int end = start;
    while (end < parrotCount &&
           weights[static_cast<std::size_t>(end)] == weights[static_cast<std::size_t>(start)]) {
      end++;
    }
    const int weight = weights[static_cast<std::size_t>(start)];
    int remaining = end - start;
    start = end;
    if (weight == 0) continue;
    for (int chunk = 1; remaining > 0; chunk <<= 1) {
      const int take = std::min(chunk, remaining);
      const int shift = take * weight;
      const int wordShift = shift / 64;
      const int bitShift = shift % 64;
      const int lastWord = limit / 64;
      if (bitShift == 0) {
        for (int word = lastWord; word >= 0; word--) {
          reachable[static_cast<std::size_t>(word + wordShift)] |=
              reachable[static_cast<std::size_t>(word)];
        }
      } else {
        for (int word = lastWord; word >= 0; word--) {
          const std::uint64_t value = reachable[static_cast<std::size_t>(word)];
          reachable[static_cast<std::size_t>(word + wordShift)] |= value << bitShift;
          reachable[static_cast<std::size_t>(word + wordShift + 1)] |=
              value >> (64 - bitShift);
        }
      }
      limit += shift;
      remaining -= take;
    }
  }
  int best = 0;
  for (int sum = scaledTotal / 2; sum >= 0; sum--) {
    if ((reachable[static_cast<std::size_t>(sum / 64)] >> (sum % 64)) & 1U) {
      best = sum;
      break;
    }
  }
  std::printf("%d\n", (scaledTotal - 2 * best) * commonDivisor);
  return 0;
}
