#include <cstdio>
#include <cstring>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  char firstNumber[1005];
  char secondNumber[1005];
  while (testCount--) {
    if (std::scanf("%1000s", firstNumber) != 1) return 0;
    if (std::scanf("%1000s", secondNumber) != 1) return 0;
    int firstLength = static_cast<int>(std::strlen(firstNumber));
    int secondLength = static_cast<int>(std::strlen(secondNumber));
    int totalLength = firstLength > secondLength ? firstLength : secondLength;
    int lastCommon = -1;
    for (int index = 0; index < totalLength; index++) {
      char firstBit = index < firstLength ? firstNumber[index] : '0';
      char secondBit = index < secondLength ? secondNumber[index] : '0';
      if (firstBit == '1' && secondBit == '1') lastCommon = index;
    }
    if (lastCommon < 0) {
      std::printf("relatively prime\n");
      continue;
    }
    for (int index = 0; index <= lastCommon; index++) {
      char firstBit = index < firstLength ? firstNumber[index] : '0';
      char secondBit = index < secondLength ? secondNumber[index] : '0';
      std::putchar(firstBit == '1' && secondBit == '1' ? '1' : '0');
    }
    std::putchar('\n');
  }
  return 0;
}
