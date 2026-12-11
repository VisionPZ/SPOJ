#include <cstdio>
#include <cstring>

static const int offset = 50;
static int digits[12];
static int digitCount;
static long long memo[12][101][2];

static long long countUpTo(long long limit) {
  if (limit < 0) return 0;
  char buffer[24];
  const int length = std::snprintf(buffer, sizeof(buffer), "%lld", limit);
  digitCount = length;
  for (int index = 0; index < length; index++) digits[index] = buffer[index] - '0';
  std::memset(memo, -1, sizeof(memo));
  struct Solver {
    static long long solve(int position, int difference, bool tight) {
      if (position == digitCount) return difference == 1 ? 1 : 0;
      long long &cached = memo[position][difference + offset][tight ? 1 : 0];
      if (cached != -1) return cached;
      const int bound = tight ? digits[position] : 9;
      long long total = 0;
      for (int digit = 0; digit <= bound; digit++) {
        const int location = digitCount - position;
        const int next = difference + (location % 2 == 0 ? digit : -digit);
        total += solve(position + 1, next, tight && digit == bound);
      }
      return cached = total;
    }
  };
  return Solver::solve(0, 0, true);
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long from, to;
    if (std::scanf("%lld %lld", &from, &to) != 2) return 0;
    std::printf("%lld\n", countUpTo(to) - countUpTo(from - 1));
  }
  return 0;
}
