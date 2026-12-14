#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    char text[32] = {};
    if (std::scanf("%31s", text) != 1) return 0;
    int image[26];
    bool valid = true;
    for (int index = 0; index < 26; index++) {
      image[index] = text[index] - 'A';
      if (image[index] < 0 || image[index] >= 26) valid = false;
    }
    if (!valid) return 0;
    int lengthCount[27] = {0};
    bool seen[26] = {false};
    for (int start = 0; start < 26; start++) {
      if (seen[start]) continue;
      int length = 0;
      int current = start;
      while (!seen[current]) {
        seen[current] = true;
        current = image[current];
        length++;
      }
      lengthCount[length]++;
    }
    bool square = true;
    for (int length = 2; length <= 26; length += 2) {
      if (lengthCount[length] % 2 != 0) square = false;
    }
    std::printf("%s\n", square ? "Yes" : "No");
  }
  return 0;
}
