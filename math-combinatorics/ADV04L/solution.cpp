#include <cstdio>

int main() {
  const int tableSize = 90;
  long long fibonacci[tableSize + 1];
  fibonacci[0] = 1;
  fibonacci[1] = 2;
  for (int index = 2; index <= tableSize; index++) {
    fibonacci[index] = fibonacci[index - 1] + fibonacci[index - 2];
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long miles;
    if (std::scanf("%lld", &miles) != 1) return 0;
    long long kilometers = 0;
    for (int index = tableSize; index >= 0 && miles > 0; index--) {
      if (fibonacci[index] <= miles) {
        miles -= fibonacci[index];
        kilometers += fibonacci[index + 1];
      }
    }
    std::printf("%lld\n", kilometers);
  }
  return 0;
}
