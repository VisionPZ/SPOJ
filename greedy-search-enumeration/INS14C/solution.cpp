#include <cstdio>

static const int MAXN = 1000;

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static char text[MAXN + 2];
  static char result[MAXN + 2];
  while (caseCount--) {
    int length, keep;
    if (std::scanf("%d %d", &length, &keep) != 2) return 0;
    if (std::scanf("%s", text) != 1) return 0;
    int removals = length - keep;
    int firstMoves = (removals + 1) / 2;
    int secondMoves = removals / 2;
    int ones = 0;
    for (int index = 0; index < length; index++) {
      if (text[index] == '1') ones++;
    }
    int zeros = length - ones;
    if (firstMoves > ones) {
      for (int index = 0; index < keep; index++) result[index] = '0';
      result[keep] = '\0';
    } else if (secondMoves > zeros) {
      for (int index = 0; index < keep; index++) result[index] = '1';
      result[keep] = '\0';
    } else {
      int oneQuota = firstMoves;
      int zeroQuota = secondMoves;
      int position = 0;
      for (int index = 0; index < length; index++) {
        if (text[index] == '1' && oneQuota > 0) {
          oneQuota--;
          continue;
        }
        if (text[index] == '0' && zeroQuota > 0) {
          zeroQuota--;
          continue;
        }
        result[position++] = text[index];
      }
      result[position] = '\0';
    }
    std::printf("%s\n", result);
  }
  return 0;
}
