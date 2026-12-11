#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    unsigned long long n;
    if (std::scanf("%llu", &n) != 1) return 0;
    unsigned long long block = 5;
    int length = 1;
    while (n > block) {
      n -= block;
      block *= 5;
      length++;
    }
    unsigned long long index = n - 1;
    char digits[32];
    for (int position = length - 1; position >= 0; position--) {
      digits[position] = "manku"[index % 5];
      index /= 5;
    }
    digits[length] = 0;
    std::printf("%s\n", digits);
  }
  return 0;
}
