#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int rowCount;
    int columnCount;
    if (std::scanf("%d %d", &rowCount, &columnCount) != 2) return 0;
    int combined = 0;
    for (int row = 0; row < rowCount; row++) {
      int values[50];
      for (int column = 0; column < columnCount; column++) {
        if (std::scanf("%d", &values[column]) != 1) return 0;
      }
      int rowValue = 0;
      for (int column = columnCount - 1; column >= 0; column--) {
        int value = values[column];
        rowValue = value > rowValue ? value : value - 1;
      }
      combined ^= rowValue;
    }
    std::printf("%s\n", combined != 0 ? "FIRST" : "SECOND");
  }
  return 0;
}
