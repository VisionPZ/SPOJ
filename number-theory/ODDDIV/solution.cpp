#include <algorithm>
#include <cstdio>
#include <vector>

static const int kLimit = 100000;
static const int kMaxK = 10000;

static long long IntegerSquareRoot(long long value) {
  long long low = 0;
  long long high = kLimit + 1;
  while (high - low > 1) {
    long long middle = (low + high) / 2;
    if (middle * middle <= value) {
      low = middle;
    } else {
      high = middle;
    }
  }
  return low;
}

int main() {
  static char inputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof(inputBuffer));
  std::vector<int> smallestPrime(kLimit + 1, 0);
  for (int value = 2; value <= kLimit; value++) {
    if (smallestPrime[value] != 0) continue;
    for (int multiple = value; multiple <= kLimit; multiple += value) {
      if (smallestPrime[multiple] == 0) smallestPrime[multiple] = value;
    }
  }
  std::vector<std::vector<int>> byDivisorCount(kMaxK + 1);
  for (int value = 1; value <= kLimit; value++) {
    int remaining = value;
    int count = 1;
    while (remaining > 1) {
      int prime = smallestPrime[remaining];
      int exponent = 0;
      while (remaining % prime == 0) {
        remaining /= prime;
        exponent++;
      }
      count *= 2 * exponent + 1;
    }
    if (count <= kMaxK) byDivisorCount[count].push_back(value);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    int divisorTarget;
    long long low;
    long long high;
    if (std::scanf("%d %lld %lld", &divisorTarget, &low, &high) != 3) return 0;
    long long first = IntegerSquareRoot(low - 1) + 1;
    long long last = IntegerSquareRoot(high);
    int answer = 0;
    if (divisorTarget >= 1 && divisorTarget <= kMaxK) {
      const std::vector<int>& roots = byDivisorCount[divisorTarget];
      answer = static_cast<int>(
          std::upper_bound(roots.begin(), roots.end(), static_cast<int>(last)) -
          std::lower_bound(roots.begin(), roots.end(), static_cast<int>(first)));
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
