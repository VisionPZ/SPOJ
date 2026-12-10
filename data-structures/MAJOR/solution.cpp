#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static int counts[2001];
  while (caseCount--) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    for (int index = 0; index < 2001; index++) counts[index] = 0;
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      counts[value + 1000]++;
    }
    int answer = 0;
    bool found = false;
    for (int index = 0; index < 2001; index++) {
      if (counts[index] > elementCount / 2) {
        answer = index - 1000;
        found = true;
        break;
      }
    }
    if (found) {
      std::printf("YES %d\n", answer);
    } else {
      std::printf("NO\n");
    }
  }
  return 0;
}
