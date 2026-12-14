#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char text[100002];
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    if (std::scanf("%100001s", text) != 1) return 0;
    int mismatches = 0;
    for (int left = 0; left < length / 2; left++) {
      if (text[left] != text[length - 1 - left]) mismatches++;
    }
    std::printf("Case %d:\n", caseIndex);
    int queryCount;
    if (std::scanf("%d", &queryCount) != 1) return 0;
    for (int query = 0; query < queryCount; query++) {
      int position;
      char value;
      if (std::scanf("%d %c", &position, &value) != 2) return 0;
      int index = position - 1;
      int left = index < length - 1 - index ? index : length - 1 - index;
      int right = length - 1 - left;
      if (left != right) {
        if (text[left] != text[right]) mismatches--;
        text[index] = value;
        if (text[left] != text[right]) mismatches++;
      } else {
        text[index] = value;
      }
      std::printf("%s\n", mismatches == 0 ? "YES" : "NO");
    }
  }
  return 0;
}
