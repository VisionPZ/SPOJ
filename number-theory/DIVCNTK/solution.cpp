#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

using u64 = unsigned long long;
using std::size_t;

static std::vector<int> primes;

static u64 isqrt(u64 value) {
  u64 root = (u64)std::sqrt((long double)value);
  while ((root + 1) <= value / (root + 1)) root++;
  while (root > 0 && root > value / root) root--;
  return root;
}

static void buildPrimes(int limit) {
  std::vector<bool> composite((size_t)limit + 1, false);
  for (int value = 2; value <= limit; value++) {
    if (composite[(size_t)value]) continue;
    primes.push_back(value);
    if ((long long)value * value <= limit)
      for (int multiple = value * value; multiple <= limit; multiple += value)
        composite[(size_t)multiple] = true;
  }
}

struct Solver {
  u64 bound = 0;
  u64 root = 0;
  int count = 0;
  std::vector<u64> value;
  std::vector<u64> primeCount;

  int slot(u64 v) const {
    if (v <= root) return count - (int)v + 1;
    return (int)(bound / v);
  }

  void prepare(u64 n) {
    bound = n;
    root = isqrt(n);
    value.assign(1, 0);
    for (u64 left = 1, right; left <= n; left = right + 1) {
      right = n / (n / left);
      value.push_back(n / left);
    }
    count = (int)value.size() - 1;
    primeCount.assign((size_t)count + 1, 0);
    for (int index = 1; index <= count; index++)
      primeCount[(size_t)index] = value[(size_t)index] - 1;
    for (size_t primeIndex = 0; primeIndex < primes.size(); primeIndex++) {
      u64 prime = (u64)primes[primeIndex];
      if (prime > root) break;
      u64 before = primeCount[(size_t)slot(prime - 1)];
      u64 square = prime * prime;
      int last = square <= root ? count - (int)square + 1 : (int)(n / square);
      for (int index = 1; index <= last; index++) {
        u64 quotient = value[(size_t)index] / prime;
        primeCount[(size_t)index] -=
            primeCount[(size_t)slot(quotient)] - before;
      }
    }
  }

  u64 sumAbove(u64 v, int excluded, u64 k) const {
    if (excluded < (int)primes.size() &&
        (u64)primes[(size_t)excluded] > v)
      return 0;
    u64 result =
        (k + 1) * (primeCount[(size_t)slot(v)] - (u64)excluded);
    for (int index = excluded; index < (int)primes.size(); index++) {
      u64 prime = (u64)primes[(size_t)index];
      if (prime > v / prime) break;
      result += (k + 1) * sumAbove(v / prime, index + 1, k);
      u64 power = prime * prime;
      u64 exponent = 2;
      while (power <= v) {
        result += (exponent * k + 1) * (1 + sumAbove(v / power, index + 1, k));
        if (power > v / prime) break;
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
  std::vector<u64> ns((size_t)caseCount);
  std::vector<u64> ks((size_t)caseCount);
  for (int index = 0; index < caseCount; index++)
    if (std::scanf("%llu %llu", &ns[(size_t)index], &ks[(size_t)index]) != 2)
      return 0;
  buildPrimes(1000000);
  std::vector<int> order((size_t)caseCount);
  for (int index = 0; index < caseCount; index++) order[(size_t)index] = index;
  std::sort(order.begin(), order.end(), [&](int a, int b) {
    if (ns[(size_t)a] != ns[(size_t)b]) return ns[(size_t)a] < ns[(size_t)b];
    if (ks[(size_t)a] != ks[(size_t)b]) return ks[(size_t)a] < ks[(size_t)b];
    return a < b;
  });
  std::vector<u64> answers((size_t)caseCount, 0);
  Solver solver;
  bool ready = false;
  int previous = -1;
  for (size_t position = 0; position < order.size(); position++) {
    int current = order[position];
    u64 n = ns[(size_t)current];
    u64 k = ks[(size_t)current];
    if (!ready || n != solver.bound) {
      solver.prepare(n);
      ready = true;
      previous = -1;
    }
    if (previous >= 0 && ks[(size_t)previous] == k) {
      answers[(size_t)current] = answers[(size_t)previous];
    } else {
      answers[(size_t)current] = 1 + solver.sumAbove(n, 0, k);
    }
    previous = current;
  }
  for (int index = 0; index < caseCount; index++)
    std::printf("%llu\n", answers[(size_t)index]);
  return 0;
}
