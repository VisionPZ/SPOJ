#include <algorithm>
#include <cstdio>
#include <vector>

int power(int base, int exponent) {
  long long result = 1;
  long long factor = base;
  while (exponent > 0) {
    if (exponent & 1) result = result * factor % 1000000007;
    factor = factor * factor % 1000000007;
    exponent >>= 1;
  }
  return static_cast<int>(result);
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> queries(caseCount);
  int maximum = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) return 0;
    maximum = std::max(maximum, queries[index]);
  }
  std::vector<char> composite(maximum + 1, 0);
  std::vector<int> primes;
  for (int value = 2; value <= maximum; value++) {
    if (composite[value]) continue;
    primes.push_back(value);
    if (static_cast<long long>(value) * value <= maximum) {
      for (long long multiple = static_cast<long long>(value) * value;
           multiple <= maximum; multiple += value) {
        composite[static_cast<int>(multiple)] = 1;
      }
    }
  }
  std::vector<int> totients(caseCount);
  int maximumFactor = 0;
  for (int index = 0; index < caseCount; index++) {
    int remaining = queries[index];
    int totient = remaining;
    for (int prime : primes) {
      if (static_cast<long long>(prime) * prime > remaining) break;
      if (remaining % prime != 0) continue;
      totient -= totient / prime;
      while (remaining % prime == 0) remaining /= prime;
    }
    if (remaining > 1) totient -= totient / remaining;
    totients[index] = totient;
    int primeCount = static_cast<int>(
        std::upper_bound(primes.begin(), primes.end(), queries[index]) -
        primes.begin());
    maximumFactor = std::max(maximumFactor, primeCount - totient);
  }
  if (maximumFactor < 0) maximumFactor = 0;
  std::vector<int> factorials(maximumFactor + 1);
  factorials[0] = 1;
  for (int index = 1; index <= maximumFactor; index++) {
    factorials[index] = static_cast<int>(
        static_cast<long long>(factorials[index - 1]) * index % 1000000006);
  }
  for (int index = 0; index < caseCount; index++) {
    int primeCount = static_cast<int>(
        std::upper_bound(primes.begin(), primes.end(), queries[index]) -
        primes.begin());
    int factor = std::max(0, primeCount - totients[index]);
    std::printf("%d\n", power(totients[index], factorials[factor]));
  }
  return 0;
}
