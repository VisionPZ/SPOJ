#include <algorithm>
#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  static char text[3005];
  static int oddRadius[3005];
  static int evenRadius[3005];
  while (testCount-- > 0) {
    if (std::scanf("%3000s", text) != 1) return 0;
    int length = 0;
    while (text[length] != '\0') length++;
    for (int index = 0, left = 0, right = -1; index < length; index++) {
      int radius = index > right ? 1
                                 : std::min(oddRadius[left + right - index],
                                            right - index + 1);
      while (index - radius >= 0 && index + radius < length &&
             text[index - radius] == text[index + radius]) {
        radius++;
      }
      oddRadius[index] = radius;
      if (index + radius - 1 > right) {
        left = index - radius + 1;
        right = index + radius - 1;
      }
    }
    for (int index = 0, left = 0, right = -1; index < length; index++) {
      int radius = index > right
                       ? 0
                       : std::min(evenRadius[left + right - index + 1],
                                  right - index + 1);
      while (index - radius - 1 >= 0 && index + radius < length &&
             text[index - radius - 1] == text[index + radius]) {
        radius++;
      }
      evenRadius[index] = radius;
      if (index + radius - 1 > right) {
        left = index - radius;
        right = index + radius - 1;
      }
    }
    int bestLength = 0;
    for (int index = 0; index < length; index++) {
      bestLength = std::max(bestLength, 2 * oddRadius[index] - 1);
      bestLength = std::max(bestLength, 2 * evenRadius[index]);
    }
    int bestCount = 0;
    for (int index = 0; index < length; index++) {
      if (2 * oddRadius[index] - 1 == bestLength) bestCount++;
      if (2 * evenRadius[index] == bestLength) bestCount++;
    }
    std::printf("%d %d\n", bestLength, bestCount);
  }
  return 0;
}
