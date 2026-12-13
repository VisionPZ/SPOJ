#include <cstdio>

int main() {
  static char inputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof(inputBuffer));
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long bestEnding = 0;
    long long waysEnding = 0;
    long long bestOverall = 0;
    long long waysOverall = 0;
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      if (index == 0 || bestEnding + value < value) {
        bestEnding = value;
        waysEnding = 1;
      } else if (bestEnding + value == value) {
        bestEnding += value;
        waysEnding += 1;
      } else {
        bestEnding += value;
      }
      if (index == 0 || bestEnding > bestOverall) {
        bestOverall = bestEnding;
        waysOverall = waysEnding;
      } else if (bestEnding == bestOverall) {
        waysOverall += waysEnding;
      }
    }
    std::printf("%lld %lld\n", bestOverall, waysOverall);
  }
  return 0;
}
