#include <cstdio>
#include <cstring>
#include <vector>

static const int maxLength = 1000005;
static char text[maxLength];
static char pattern[maxLength];
static int failure[maxLength];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  bool first = true;
  while (caseCount--) {
    if (std::scanf("%s %s", text, pattern) != 2) return 0;
    const int textLength = static_cast<int>(std::strlen(text));
    const int patternLength = static_cast<int>(std::strlen(pattern));
    failure[0] = 0;
    for (int index = 1; index < patternLength; index++) {
      int border = failure[index - 1];
      while (border > 0 && pattern[index] != pattern[border]) border = failure[border - 1];
      if (pattern[index] == pattern[border]) border++;
      failure[index] = border;
    }
    std::vector<int> positions;
    int matched = 0;
    for (int index = 0; index < textLength; index++) {
      while (matched > 0 && text[index] != pattern[matched]) matched = failure[matched - 1];
      if (text[index] == pattern[matched]) matched++;
      if (matched == patternLength) {
        positions.push_back(index - patternLength + 2);
        matched = failure[matched - 1];
      }
    }
    if (!first) std::printf("\n");
    first = false;
    if (positions.empty()) {
      std::printf("Not Found\n");
    } else {
      std::printf("%d\n", static_cast<int>(positions.size()));
      for (std::size_t index = 0; index < positions.size(); index++) {
        std::printf(index ? " %d" : "%d", positions[index]);
      }
      std::printf("\n");
    }
  }
  return 0;
}
