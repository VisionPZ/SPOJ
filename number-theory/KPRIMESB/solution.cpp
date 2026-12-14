#include <cstdio>
#include <vector>

int main() {
  const int limit = 1000000;
  std::vector<bool> isPrime(limit + 1, true);
  isPrime[0] = false;
  isPrime[1] = false;
  for (int value = 2; value * value <= limit; value++) {
    if (!isPrime[value]) continue;
    for (int multiple = value * value; multiple <= limit; multiple += value) {
      isPrime[multiple] = false;
    }
  }
  std::vector<int> primeCount(limit + 1, 0);
  for (int value = 2; value <= limit; value++) {
    primeCount[value] = primeCount[value - 1] + (isPrime[value] ? 1 : 0);
  }

  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int n;
    int k;
    if (std::scanf("%d %d", &n, &k) != 2) return 0;
    int primes[10];
    int given = 0;
    for (int index = 0; index < k; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      bool seen = false;
      for (int other = 0; other < given; other++) {
        if (primes[other] == value) seen = true;
      }
      if (!seen) primes[given++] = value;
    }
    int answer = 0;
    if (n >= 4) {
      answer = (n - 1) - primeCount[n];
      for (int mask = 1; mask < (1 << given); mask++) {
        long long product = 1;
        int bits = 0;
        for (int index = 0; index < given; index++) {
          if (mask & (1 << index)) {
            product *= primes[index];
            bits++;
            if (product > n) break;
          }
        }
        if (product > n) continue;
        long long term = n / product;
        if (bits == 1) term--;
        if (bits % 2 == 1) {
          answer -= static_cast<int>(term);
        } else {
          answer += static_cast<int>(term);
        }
      }
    }
    std::printf("Case %d: %d\n", caseIndex, answer);
  }
  return 0;
}
