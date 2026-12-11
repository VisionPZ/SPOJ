#include <cstdio>

static int digitSum(unsigned long long value) {
  int total = 0;
  while (value > 0) {
    total += static_cast<int>(value % 10);
    value /= 10;
  }
  return total;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    unsigned long long value;
    if (std::scanf("%llu", &value) != 1) return 0;
    while (value % static_cast<unsigned long long>(digitSum(value)) != 0) {
      value++;
    }
    std::printf("%llu\n", value);
  }
  return 0;
}
