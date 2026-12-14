#include <cstdio>
#include <numeric>

int main() {
  int sausages = 0;
  int tasters = 0;
  if (std::scanf("%d %d", &sausages, &tasters) != 2) return 0;
  std::printf("%d\n", tasters - std::gcd(sausages, tasters));
  return 0;
}
