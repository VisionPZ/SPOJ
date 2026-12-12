#include <cstdio>

int main() {
  long long red;
  long long brown;
  if (std::scanf("%lld %lld", &red, &brown) != 2) return 0;
  long long sum = (red + 4) / 2;
  long long product = red + brown;
  long long discriminant = sum * sum - 4 * product;
  long long root = 0;
  while ((root + 1) * (root + 1) <= discriminant) root++;
  long long longSide = (sum + root) / 2;
  long long shortSide = (sum - root) / 2;
  std::printf("%lld %lld\n", longSide, shortSide);
  return 0;
}
