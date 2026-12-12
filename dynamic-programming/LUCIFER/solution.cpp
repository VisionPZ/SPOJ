#include <cstdio>
#include <cstring>

static bool primeDifference[201];

static void buildPrimes() {
  std::memset(primeDifference, false, sizeof primeDifference);
  bool prime[101];
  std::memset(prime, true, sizeof prime);
  prime[0] = false;
  prime[1] = false;
  for (int value = 2; value * value <= 100; value++) {
    if (!prime[value]) continue;
    for (int multiple = value * value; multiple <= 100; multiple += value) prime[multiple] = false;
  }
  for (int value = 0; value <= 100; value++) {
    if (prime[value]) primeDifference[100 + value] = true;
  }
}

static long long countUpTo(long long limit) {
  if (limit < 0) return 0;
  char digits[16];
  int length = std::snprintf(digits, sizeof digits, "%lld", limit);
  long long current[2][2][201];
  long long next[2][2][201];
  std::memset(current, 0, sizeof current);
  current[0][1][100] = 1;
  for (int index = 0; index < length; index++) {
    std::memset(next, 0, sizeof next);
    int bound = digits[index] - '0';
    int sign = ((length - index) % 2 == 0) ? 1 : -1;
    for (int started = 0; started < 2; started++) {
      for (int tight = 0; tight < 2; tight++) {
        for (int difference = 0; difference <= 200; difference++) {
          long long ways = current[started][tight][difference];
          if (ways == 0) continue;
          int maximum = tight ? bound : 9;
          for (int digit = 0; digit <= maximum; digit++) {
            int nextTight = tight && digit == bound;
            int nextStarted = started || digit != 0;
            int nextDifference = difference;
            if (started || digit != 0) nextDifference += sign * digit;
            next[nextStarted][nextTight][nextDifference] += ways;
          }
        }
      }
    }
    std::memcpy(current, next, sizeof current);
  }
  long long total = 0;
  for (int started = 0; started < 2; started++) {
    for (int tight = 0; tight < 2; tight++) {
      for (int difference = 0; difference <= 200; difference++) {
        if (primeDifference[difference]) total += current[started][tight][difference];
      }
    }
  }
  return total;
}

int main() {
  buildPrimes();
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long low;
    long long high;
    if (std::scanf("%lld %lld", &low, &high) != 2) return 0;
    std::printf("%lld\n", countUpTo(high) - countUpTo(low - 1));
  }
  return 0;
}
