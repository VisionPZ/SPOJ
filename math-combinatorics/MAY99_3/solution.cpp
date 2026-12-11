#include <cstdio>
#include <numeric>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long first, second, target;
    if (std::scanf("%lld %lld %lld", &first, &second, &target) != 3) return 0;
    const long long common = std::gcd(first, second);
    const bool possible = target <= (first > second ? first : second) && target % common == 0;
    std::printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}
