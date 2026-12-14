#include <cstdio>

typedef unsigned long long u64;

static u64 binomial(int n, int k) {
  if (k < 0 || k > n) return 0;
  u64 result = 1;
  for (int i = 1; i <= k; i++) {
    result = result * (u64)(n - k + i) / (u64)i;
  }
  return result;
}

static void printRatio(u64 numerator, u64 denominator) {
  u64 whole = numerator / denominator;
  u64 remainder = numerator % denominator;
  unsigned __int128 scaled = (unsigned __int128)remainder * 10000000;
  u64 fraction = (u64)(scaled / denominator);
  unsigned __int128 rest = scaled % denominator;
  if (rest * 2 >= denominator) {
    fraction++;
  }
  if (fraction == 10000000) {
    fraction = 0;
    whole++;
  }
  std::printf("%llu.%07llu\n", whole, fraction);
}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int teamCount;
    int collegeCount;
    if (std::scanf("%d %d", &teamCount, &collegeCount) != 2) return 0;
    if (collegeCount % 2 == 0) {
      printRatio((u64)(teamCount + 1), 2);
    } else {
      int below = (collegeCount - 1) / 2;
      u64 denominator = binomial(teamCount, collegeCount);
      u64 numerator = 0;
      for (int rank = 1; rank <= teamCount; rank++) {
        u64 ways = binomial(rank - 1, below) * binomial(teamCount - rank, below);
        numerator += (u64)rank * ways;
      }
      printRatio(numerator, denominator);
    }
  }
  return 0;
}
