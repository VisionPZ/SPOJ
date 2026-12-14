#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

static const int CAP = 100000000;
static int limit;
static uint32_t *prefixDiv;
static int8_t *mobius;

static long long isqrt(long long value) {
  long long root = (long long)std::sqrt((long double)value);
  while ((root + 1) * (root + 1) <= value) root++;
  while (root * root > value) root--;
  return root;
}

static void build(int bound) {
  limit = bound;
  prefixDiv = (uint32_t *)std::malloc((size_t)(bound + 1) * sizeof(uint32_t));
  mobius = (int8_t *)std::malloc((size_t)(bound + 1));
  uint16_t *divCount = (uint16_t *)std::malloc((size_t)(bound + 1) * sizeof(uint16_t));
  uint8_t *power = (uint8_t *)std::malloc((size_t)(bound + 1));
  int *primes = (int *)std::malloc((size_t)((bound < 100000 ? bound : bound / 10) + 100) * sizeof(int));
  int primeCount = 0;
  divCount[1] = 1;
  mobius[1] = 1;
  for (int value = 2; value <= bound; value++) {
    if (divCount[value] == 0) {
      primes[primeCount++] = value;
      divCount[value] = 2;
      power[value] = 1;
      mobius[value] = -1;
    }
    for (int index = 0; index < primeCount; index++) {
      long long next = (long long)value * primes[index];
      if (next > bound) break;
      if (value % primes[index] == 0) {
        power[next] = power[value] + 1;
        divCount[next] = (uint16_t)(divCount[value] / (power[value] + 1) * (power[value] + 2));
        mobius[next] = 0;
        break;
      }
      power[next] = 1;
      divCount[next] = (uint16_t)(divCount[value] * 2);
      mobius[next] = (int8_t)-mobius[value];
    }
  }
  prefixDiv[0] = 0;
  for (int value = 1; value <= bound; value++)
    prefixDiv[value] = prefixDiv[value - 1] + divCount[value];
  std::free(divCount);
  std::free(power);
  std::free(primes);
}

static long long queryN;
static long long rootN;
static std::vector<long long> memo;

static inline int slot(long long value) {
  return (int)(rootN + queryN / value);
}

static long long divisorPrefix(long long value) {
  if (value <= limit) return prefixDiv[value];
  int index = slot(value);
  if (memo[index] >= 0) return memo[index];
  long long root = isqrt(value);
  long long total = 0;
  for (long long divisor = 1; divisor <= root; divisor++) total += value / divisor;
  total = 2 * total - root * root;
  return memo[index] = total;
}

static long long triplePrefix(long long value) {
  long long total = 0;
  for (long long left = 1, right; left <= value; left = right + 1) {
    long long quotient = value / left;
    right = value / quotient;
    total += quotient * (divisorPrefix(right) - divisorPrefix(left - 1));
  }
  return total;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<long long> queries((size_t)caseCount);
  long long largest = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%lld", &queries[(size_t)index]) != 1) return 0;
    if (queries[(size_t)index] > largest) largest = queries[(size_t)index];
  }
  build((int)(largest < CAP ? largest : CAP));
  for (int index = 0; index < caseCount; index++) {
    queryN = queries[(size_t)index];
    rootN = isqrt(queryN);
    if (queryN > limit) memo.assign((size_t)(2 * rootN + 2), -1);
    long long answer = 0;
    for (long long divisor = 1; divisor * divisor <= queryN; divisor++) {
      int sign = mobius[divisor];
      if (sign != 0) answer += sign * triplePrefix(queryN / (divisor * divisor));
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
