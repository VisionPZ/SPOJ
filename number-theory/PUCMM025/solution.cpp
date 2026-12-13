#include <cstdio>

int main() {
  static char inputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  char number[260];
  while (std::scanf("%259s", number) == 1) {
    int length = 0;
    while (number[length] != '\0') length++;
    int digitSum = 0;
    int remainderSeven = 0;
    for (int index = 0; index < length; index++) {
      int digit = number[index] - '0';
      digitSum += digit;
      remainderSeven = (remainderSeven * 10 + digit) % 7;
    }
    int lastDigit = number[length - 1] - '0';
    int lastTwo = lastDigit;
    if (length >= 2) lastTwo = (number[length - 2] - '0') * 10 + lastDigit;
    int lastThree = lastTwo;
    if (length >= 3) lastThree = (number[length - 3] - '0') * 100 + lastTwo;
    bool divides[10] = {false,
                        true,
                        lastDigit % 2 == 0,
                        digitSum % 3 == 0,
                        lastTwo % 4 == 0,
                        lastDigit == 0 || lastDigit == 5,
                        lastDigit % 2 == 0 && digitSum % 3 == 0,
                        remainderSeven == 0,
                        lastThree % 8 == 0,
                        digitSum % 9 == 0};
    int count = 0;
    for (int index = 0; index < length; index++) {
      int digit = number[index] - '0';
      if (divides[digit]) count++;
    }
    std::printf("%d\n", count);
  }
  return 0;
}
