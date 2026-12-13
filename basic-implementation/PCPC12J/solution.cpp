#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    int frequency[101] = {0};
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      frequency[value]++;
    }
    int bestValue = -1;
    int bestFrequency = 0;
    for (int divisor = 1; divisor <= 100; divisor++) {
      int count = frequency[divisor];
      if (count > 0 && count % divisor == 0 && count > bestFrequency) {
        bestFrequency = count;
        bestValue = divisor;
      }
    }
    std::printf("%d\n", bestValue);
  }
  return 0;
}
