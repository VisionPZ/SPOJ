#include <cmath>
#include <cstdio>

using U128 = unsigned __int128;
using U64 = unsigned long long;

static U64 isqrtU128(U128 value) {
  if (value == 0) return 0;
  long double approximate = std::sqrt((long double)value);
  U64 root = (U64)approximate;
  while ((U128)root * root > value) root--;
  while ((U128)(root + 1) * (root + 1) <= value) root++;
  return root;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    U64 value;
    if (std::scanf("%llu", &value) != 1) return 0;
    U128 k = value;
    U128 discriminant = 5 * k * k + 2 * k + 1;
    U64 root = isqrtU128(discriminant);
    std::printf("%d\n", (U128)root * root == discriminant ? 1 : 0);
  }
  return 0;
}
