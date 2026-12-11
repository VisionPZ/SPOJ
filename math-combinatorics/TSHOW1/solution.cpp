#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    unsigned long long rank;
    if (std::scanf("%llu", &rank) != 1) return 0;
    unsigned long long length = 1;
    unsigned long long block = 2;
    while (rank > block) {
      rank -= block;
      block <<= 1;
      length++;
    }
    const unsigned long long index = rank - 1;
    for (unsigned long long bit = length; bit > 0; bit--) {
      std::printf("%c", ((index >> (bit - 1)) & 1) ? '6' : '5');
    }
    std::printf("\n");
  }
  return 0;
}
