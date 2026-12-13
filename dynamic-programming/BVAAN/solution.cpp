#include <algorithm>
#include <cstdio>
#include <cstring>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    char first[105];
    char second[105];
    int length;
    if (std::scanf("%104s", first) != 1) return 0;
    if (std::scanf("%104s", second) != 1) return 0;
    if (std::scanf("%d", &length) != 1) return 0;
    int firstSize = static_cast<int>(std::strlen(first));
    int secondSize = static_cast<int>(std::strlen(second));
    if (length > firstSize || length > secondSize) {
      std::printf("0\n");
      continue;
    }
    static int previous[105][105];
    static int current[105][105];
    for (int column = 0; column <= secondSize; column++) {
      previous[column][0] = 0;
      for (int picked = 1; picked <= length; picked++) previous[column][picked] = -1;
    }
    for (int row = 1; row <= firstSize; row++) {
      for (int column = 0; column <= secondSize; column++) {
        current[column][0] = 0;
        for (int picked = 1; picked <= length; picked++) current[column][picked] = -1;
      }
      for (int column = 1; column <= secondSize; column++) {
        int top = std::min(std::min(row, column), length);
        bool equal = first[row - 1] == second[column - 1];
        int value = first[row - 1];
        for (int picked = 1; picked <= top; picked++) {
          int best = std::max(previous[column][picked], current[column - 1][picked]);
          if (equal && previous[column - 1][picked - 1] >= 0) {
            best = std::max(best, previous[column - 1][picked - 1] + value);
          }
          current[column][picked] = best;
        }
      }
      std::memcpy(previous, current, sizeof(previous));
    }
    int answer = previous[secondSize][length];
    std::printf("%d\n", answer > 0 ? answer : 0);
  }
  return 0;
}
