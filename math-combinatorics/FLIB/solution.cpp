#include <cstdint>
#include <cstdio>

namespace {

constexpr std::uint64_t kMod = 1000000007ULL;

std::uint64_t fibonacciProduct(std::uint64_t index) {
  std::uint64_t current = 0;
  std::uint64_t next = 1;
  for (int bit = 51; bit >= 0; --bit) {
    const std::uint64_t doubled =
        current * ((2 * next + kMod - current) % kMod) % kMod;
    const std::uint64_t doubledNext =
        (current * current % kMod + next * next % kMod) % kMod;
    if ((index >> bit) & 1ULL) {
      current = doubledNext;
      next = (doubled + doubledNext) % kMod;
    } else {
      current = doubled;
      next = doubledNext;
    }
  }
  return current * next % kMod;
}

}

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int index = 0; index < caseCount; ++index) {
    unsigned long long n = 0;
    if (std::scanf("%llu", &n) != 1) {
      return 0;
    }
    std::printf("%llu\n",
                static_cast<unsigned long long>(fibonacciProduct(n * 2ULL)));
  }
  return 0;
}
