#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <vector>

static const int sieveLimit = 1000000;

static std::vector<int> primes;
static std::vector<long long> divisorPrefix;

static long long isqrt(long long value) {
  long long root = (long long)std::sqrt((long double)value);
  while ((root + 1) * (root + 1) <= value) root++;
  while (root * root > value) root--;
  return root;
}

static void buildSmallTable() {
  std::vector<int> leastPrime(sieveLimit + 1, 0);
  std::vector<int> exponent(sieveLimit + 1, 0);
  std::vector<int> rest(sieveLimit + 1, 0);
  std::vector<int> cubeDivisors(sieveLimit + 1, 0);
  cubeDivisors[1] = 1;
  for (int value = 2; value <= sieveLimit; value++) {
    if (leastPrime[value] == 0) {
      leastPrime[value] = value;
      primes.push_back(value);
      exponent[value] = 1;
      rest[value] = 1;
      cubeDivisors[value] = 4;
    }
    for (int prime : primes) {
      long long following = (long long)value * prime;
      if (following > sieveLimit) break;
      leastPrime[following] = prime;
      if (prime == leastPrime[value]) {
        exponent[following] = exponent[value] + 1;
        rest[following] = rest[value];
        cubeDivisors[following] =
            cubeDivisors[rest[value]] * (3 * exponent[following] + 1);
        break;
      }
      exponent[following] = 1;
      rest[following] = value;
      cubeDivisors[following] = cubeDivisors[value] * 4;
    }
  }
  divisorPrefix.assign(sieveLimit + 1, 0);
  for (int value = 1; value <= sieveLimit; value++)
    divisorPrefix[value] = divisorPrefix[value - 1] + cubeDivisors[value];
}

struct QueryState {
  long long bound = 0;
  long long root = 0;
  int slotCount = 0;
  std::vector<long long> slotValue;
  std::vector<long long> primeCount;

  int slot(long long value) const {
    if (value <= root) return slotCount - (int)value + 1;
    return (int)(bound / value);
  }

  void prepare(long long n) {
    bound = n;
    root = isqrt(n);
    slotValue.assign(1, 0);
    for (long long left = 1, right; left <= n; left = right + 1) {
      right = n / (n / left);
      slotValue.push_back(n / left);
    }
    slotCount = (int)slotValue.size() - 1;
    primeCount.assign((std::size_t)slotCount + 1, 0);
    for (int index = 1; index <= slotCount; index++)
      primeCount[(std::size_t)index] = slotValue[(std::size_t)index] - 1;
    for (int primeIndex = 0; primeIndex < (int)primes.size(); primeIndex++) {
      long long prime = primes[(std::size_t)primeIndex];
      if (prime * prime > n) break;
      long long alreadyCounted = primeCount[(std::size_t)slot(prime - 1)];
      long long square = prime * prime;
      int last = square <= root ? slotCount - (int)square + 1
                                : (int)(n / square);
      for (int index = 1; index <= last; index++) {
        long long quotient = slotValue[(std::size_t)index] / prime;
        primeCount[(std::size_t)index] -=
            primeCount[(std::size_t)slot(quotient)] - alreadyCounted;
      }
    }
  }

  long long sumAbove(long long value, int excluded) const {
    if (excluded >= (int)primes.size() || primes[(std::size_t)excluded] > value)
      return 0;
    long long result =
        4 * (primeCount[(std::size_t)slot(value)] - excluded);
    for (int index = excluded; index < (int)primes.size(); index++) {
      long long prime = primes[(std::size_t)index];
      if (prime * prime > value) break;
      result += 4 * sumAbove(value / prime, index + 1);
      long long power = prime * prime;
      int exponent = 2;
      while (power <= value) {
        result += (long long)(3 * exponent + 1) *
                  (1 + sumAbove(value / power, index + 1));
        if (power > value / prime) break;
        power *= prime;
        exponent++;
      }
    }
    return result;
  }
};

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<long long> queries((std::size_t)caseCount);
  for (int index = 0; index < caseCount; index++)
    if (std::scanf("%lld", &queries[(std::size_t)index]) != 1) return 0;
  buildSmallTable();
  std::vector<long long> ordered = queries;
  std::sort(ordered.begin(), ordered.end());
  ordered.erase(std::unique(ordered.begin(), ordered.end()), ordered.end());
  std::vector<long long> answers(ordered.size(), 0);
  QueryState state;
  for (std::size_t index = 0; index < ordered.size(); index++) {
    if (ordered[index] <= sieveLimit) {
      answers[index] = divisorPrefix[(std::size_t)ordered[index]];
    } else {
      state.prepare(ordered[index]);
      answers[index] = 1 + state.sumAbove(ordered[index], 0);
    }
  }
  for (int index = 0; index < caseCount; index++) {
    std::size_t position =
        (std::size_t)(std::lower_bound(ordered.begin(), ordered.end(),
                                      queries[(std::size_t)index]) -
                      ordered.begin());
    std::printf("%lld\n", answers[position]);
  }
  return 0;
}
