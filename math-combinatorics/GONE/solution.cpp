#include <cstdio>
#include <cstring>

static int digits[12];
static int digitCount;
static bool primeSum[82];
static long long memo[12][82][2];

static long long countUpTo(long long limit) {
  if (limit < 0) return 0;
  digitCount = 0;
  char buffer[24];
  const int length = std::snprintf(buffer, sizeof(buffer), "%lld", limit);
  for (int index = 0; index < length; index++) digits[index] = buffer[index] - '0';
  digitCount = length;
  std::memset(memo, -1, sizeof(memo));
  struct Solver {
    static long long solve(int position, int sum, bool tight) {
      if (position == digitCount) return primeSum[sum] ? 1 : 0;
      long long &cached = memo[position][sum][tight ? 1 : 0];
      if (cached != -1) return cached;
      const int bound = tight ? digits[position] : 9;
      long long total = 0;
      for (int digit = 0; digit <= bound; digit++) {
        total += solve(position + 1, sum + digit, tight && digit == bound);
      }
      return cached = total;
    }
  };
  return Solver::solve(0, 0, true);
}

int main() {
  bool composite[82] = {};
  composite[0] = composite[1] = true;
  for (int value = 2; value * value <= 81; value++) {
    if (composite[value]) continue;
    for (int multiple = value * value; multiple <= 81; multiple += value) {
      composite[multiple] = true;
    }
  }
  for (int value = 2; value <= 81; value++) primeSum[value] = !composite[value];
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long from, to;
    if (std::scanf("%lld %lld", &from, &to) != 2) return 0;
    std::printf("%lld\n", countUpTo(to) - countUpTo(from - 1));
  }
  return 0;
}
