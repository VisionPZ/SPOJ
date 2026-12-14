#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    unsigned long long vertices;
    if (std::scanf("%llu", &vertices) != 1) return 0;
    unsigned long long doubled = 2ULL * (vertices + 1ULL);
    std::printf("%llu\n", (doubled / 3ULL) % 1000000007ULL);
  }
  return 0;
}
