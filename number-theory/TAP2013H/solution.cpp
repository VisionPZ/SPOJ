#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  const int limit = 1000000;
  std::vector<char> isPrime(limit + 1, 1);
  isPrime[0] = 0;
  isPrime[1] = 0;
  for (int value = 2; value * value <= limit; value++) {
    if (!isPrime[value]) continue;
    for (int multiple = value * value; multiple <= limit; multiple += value) {
      isPrime[multiple] = 0;
    }
  }
  std::vector<int> factorSum(limit + 1, 0);
  for (int prime = 2; prime <= limit; prime++) {
    if (!isPrime[prime]) continue;
    for (int multiple = prime; multiple <= limit; multiple += prime) {
      factorSum[multiple] += prime;
    }
  }
  std::vector<int> order(limit + 1, 0);
  int maxOrder = 0;
  for (int number = 2; number <= limit; number++) {
    order[number] = factorSum[number] == number ? 1 : order[factorSum[number]] + 1;
    maxOrder = std::max(maxOrder, order[number]);
  }
  std::vector<std::vector<int>> positions(maxOrder + 1);
  for (int number = 2; number <= limit; number++) {
    positions[order[number]].push_back(number);
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  while (queryCount--) {
    int low, high, wanted;
    if (std::scanf("%d %d %d", &low, &high, &wanted) != 3) return 0;
    long long answer = 0;
    if (wanted >= 1 && wanted <= maxOrder) {
      const std::vector<int>& list = positions[wanted];
      answer = std::upper_bound(list.begin(), list.end(), high) -
               std::lower_bound(list.begin(), list.end(), low);
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
