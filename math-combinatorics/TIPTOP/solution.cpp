#include <cstdint>
#include <cstdio>

unsigned long long integerSqrt(unsigned long long value) {
  unsigned long long low = 0;
  unsigned long long high = 2000000000ULL;
  while (low + 1 < high) {
    unsigned long long middle = low + (high - low) / 2;
    if (static_cast<unsigned __int128>(middle) * middle <= value) {
      low = middle;
    } else {
      high = middle;
    }
  }
  return low;
}

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; ++index) {
    unsigned long long number = 0;
    if (std::scanf("%llu", &number) != 1) return 0;
    unsigned long long root = integerSqrt(number);
    bool square = static_cast<unsigned __int128>(root) * root == number;
    std::printf("Case %d: %s\n", index, square ? "Yes" : "No");
  }
  return 0;
}
