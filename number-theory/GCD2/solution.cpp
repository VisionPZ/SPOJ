#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int small;
    char big[260];
    if (std::scanf("%d %255s", &small, big) != 2) return 0;
    if (small == 0) {
      int start = 0;
      while (big[start] != '\0' && big[start + 1] != '\0' && big[start] == '0')
        start++;
      std::printf("%s\n", big + start);
      continue;
    }
    int remainder = 0;
    for (int index = 0; big[index] != '\0'; index++) {
      remainder = (remainder * 10 + (big[index] - '0')) % small;
    }
    int first = small;
    int second = remainder;
    while (second != 0) {
      int next = first % second;
      first = second;
      second = next;
    }
    std::printf("%d\n", first);
  }
  return 0;
}
