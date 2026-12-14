#include <cstdio>

int main() {
  const long long MOD = 1000000007LL;
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char s[10005];
  for (int c = 1; c <= caseCount; c++) {
    if (std::scanf("%10001s", s) != 1) return 0;
    long long dp[10] = {0};
    for (int i = 0; s[i] != '\0'; i++) {
      int digit = s[i] - '0';
      long long ways = 1;
      for (int e = 0; e < digit; e++) {
        ways += dp[e];
      }
      ways %= MOD;
      dp[digit] = (dp[digit] + ways) % MOD;
    }
    long long total = 0;
    for (int d = 0; d < 10; d++) {
      total += dp[d];
    }
    total %= MOD;
    std::printf("Case %d: %lld\n", c, total);
  }
  return 0;
}
