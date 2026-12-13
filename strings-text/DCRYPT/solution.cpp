#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char message[100005];
  for (int index = 0; index < caseCount; index++) {
    int key;
    if (std::scanf("%d", &key) != 1) return 0;
    if (std::scanf("%100000s", message) != 1) return 0;
    int shift = key % 26;
    bool invert = key >= 26;
    for (char* cursor = message; *cursor != '\0'; cursor++) {
      char current = *cursor;
      if (current == '.') {
        *cursor = ' ';
        continue;
      }
      bool lower = current >= 'a' && current <= 'z';
      bool upper = current >= 'A' && current <= 'Z';
      if (!lower && !upper) continue;
      char base = lower ? 'a' : 'A';
      char shifted = static_cast<char>(base + (current - base + shift) % 26);
      if (!invert) {
        *cursor = shifted;
      } else if (lower) {
        *cursor = static_cast<char>(shifted - 'a' + 'A');
      } else {
        *cursor = static_cast<char>(shifted - 'A' + 'a');
      }
    }
    std::printf("%s\n", message);
  }
  return 0;
}
