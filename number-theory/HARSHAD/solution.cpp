#include <cstdio>

namespace {

constexpr int kMaxValue = 1000000;

bool isPrime[kMaxValue + 1];
bool isGenerated[kMaxValue + 1];
int devlaliPrimePrefix[kMaxValue + 1];

int digitSum(int value) {
  int total = 0;
  while (value > 0) {
    total += value % 10;
    value /= 10;
  }
  return total;
}

void buildTables() {
  for (int value = 0; value <= kMaxValue; value++) isPrime[value] = true;
  isPrime[0] = false;
  isPrime[1] = false;
  for (int prime = 2; prime * prime <= kMaxValue; prime++) {
    if (!isPrime[prime]) continue;
    for (int multiple = prime * prime; multiple <= kMaxValue; multiple += prime) {
      isPrime[multiple] = false;
    }
  }
  for (int root = 1; root <= kMaxValue; root++) {
    int generated = root + digitSum(root);
    if (generated <= kMaxValue) isGenerated[generated] = true;
  }
  devlaliPrimePrefix[0] = 0;
  for (int value = 1; value <= kMaxValue; value++) {
    bool devlaliPrime = isPrime[value] && !isGenerated[value];
    devlaliPrimePrefix[value] = devlaliPrimePrefix[value - 1] + (devlaliPrime ? 1 : 0);
  }
}

}

int main() {
  buildTables();
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  while (queryCount-- > 0) {
    int lower, upper;
    if (std::scanf("%d %d", &lower, &upper) != 2) return 0;
    int before = lower > 0 ? devlaliPrimePrefix[lower - 1] : 0;
    std::printf("%d\n", devlaliPrimePrefix[upper] - before);
  }
  return 0;
}
