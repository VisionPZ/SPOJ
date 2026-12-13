#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

void sieveMobius(int limit, std::vector<int8_t>& mobius, std::vector<int>& primes) {
  std::vector<uint8_t> composite(limit + 1, 0);
  mobius.assign(limit + 1, 0);
  primes.clear();
  mobius[1] = 1;
  for (int value = 2; value <= limit; value++) {
    if (composite[value] == 0) {
      primes.push_back(value);
      mobius[value] = -1;
    }
    for (int prime : primes) {
      long long multiple = static_cast<long long>(value) * prime;
      if (multiple > limit) break;
      composite[multiple] = 1;
      if (value % prime == 0) {
        mobius[multiple] = 0;
        break;
      }
      mobius[multiple] = static_cast<int8_t>(-mobius[value]);
    }
  }
}

std::vector<int> buildWeightPrefix(int limit) {
  std::vector<int8_t> mobius;
  std::vector<int> primes;
  sieveMobius(limit, mobius, primes);
  std::vector<int> weight(limit + 1, 0);
  for (int prime : primes) {
    int quotient = 1;
    for (int multiple = prime; multiple <= limit; multiple += prime, quotient++) {
      weight[multiple] += mobius[quotient];
    }
  }
  for (int value = 1; value <= limit; value++) {
    weight[value] += weight[value - 1];
  }
  return weight;
}

long long countPrimeGcdPairs(const std::vector<int>& weightPrefix, int first, int second) {
  int limit = first < second ? first : second;
  long long total = 0;
  for (int left = 1; left <= limit;) {
    int firstQuotient = first / left;
    int secondQuotient = second / left;
    int right = first / firstQuotient;
    int otherRight = second / secondQuotient;
    if (otherRight < right) right = otherRight;
    if (right > limit) right = limit;
    total += static_cast<long long>(weightPrefix[right] - weightPrefix[left - 1]) *
             firstQuotient * secondQuotient;
    left = right + 1;
  }
  return total;
}

}

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> firstSides;
  std::vector<int> secondSides;
  int limit = 1;
  for (int index = 0; index < caseCount; index++) {
    int first = 0;
    int second = 0;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    firstSides.push_back(first);
    secondSides.push_back(second);
    int smaller = first < second ? first : second;
    if (smaller > limit) limit = smaller;
  }
  const std::vector<int> weightPrefix = buildWeightPrefix(limit);
  for (std::size_t index = 0; index < firstSides.size(); index++) {
    std::printf("%lld\n", countPrimeGcdPairs(weightPrefix, firstSides[index], secondSides[index]));
  }
  return 0;
}
