#include <cmath>
#include <cstdio>
#include <vector>

namespace {

const long long kModulus = 1000000007;

long long integerRoot(long long value) {
  long long root = static_cast<long long>(std::sqrt(static_cast<double>(value)));
  while (root > 0 && root * root > value) {
    root--;
  }
  while ((root + 1) * (root + 1) <= value) {
    root++;
  }
  return root;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int pointCount;
    long long unitCost;
    if (std::scanf("%d %lld", &pointCount, &unitCost) != 2) {
      return 0;
    }
    std::vector<long long> x(pointCount);
    std::vector<long long> y(pointCount);
    for (int index = 0; index < pointCount; index++) {
      if (std::scanf("%lld %lld", &x[index], &y[index]) != 2) {
        return 0;
      }
    }
    const long long kInfinity = 1LL << 62;
    const long long squaredCost = unitCost * unitCost;
    std::vector<long long> cheapest(pointCount, kInfinity);
    std::vector<char> joined(pointCount, 0);
    cheapest[0] = 0;
    long long total = 0;
    for (int step = 0; step < pointCount; step++) {
      int chosen = -1;
      for (int index = 0; index < pointCount; index++) {
        if (joined[index] == 0 &&
            (chosen < 0 || cheapest[index] < cheapest[chosen])) {
          chosen = index;
        }
      }
      joined[chosen] = 1;
      total = (total + cheapest[chosen]) % kModulus;
      for (int index = 0; index < pointCount; index++) {
        if (joined[index] != 0) {
          continue;
        }
        long long dx = x[index] - x[chosen];
        long long dy = y[index] - y[chosen];
        long long value = squaredCost * (dx * dx + dy * dy);
        long long cost = integerRoot(value);
        if (cost * cost < value) {
          cost++;
        }
        if (cost < cheapest[index]) {
          cheapest[index] = cost;
        }
      }
    }
    std::printf("Scenario #%d: %lld\n", caseIndex, total);
  }
  return 0;
}
