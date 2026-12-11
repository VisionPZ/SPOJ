#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  int character = std::fgetc(stdin);
  while (character != '\n' && character != EOF) character = std::fgetc(stdin);
  static char line[30005];
  while (caseCount--) {
    if (!std::fgets(line, sizeof(line), stdin)) break;
    int best = 0;
    int currentRun = 0;
    int currentLength = 0;
    int previousLength = -1;
    for (int index = 0;; index++) {
      const char value = line[index];
      const bool separator = value == ' ' || value == '\t' || value == '\n'
          || value == '\r' || value == 0;
      if (!separator) {
        currentLength++;
        continue;
      }
      if (currentLength > 0) {
        if (currentLength == previousLength) {
          currentRun++;
        } else {
          currentRun = 1;
          previousLength = currentLength;
        }
        if (currentRun > best) best = currentRun;
        currentLength = 0;
      }
      if (value == 0) break;
    }
    std::printf("%d\n", best);
  }
  return 0;
}
