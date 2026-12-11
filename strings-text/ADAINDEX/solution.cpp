#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int wordCount, queryCount;
  if (std::scanf("%d %d", &wordCount, &queryCount) != 2) return 0;
  std::vector<std::string> words(wordCount);
  static char buffer[1000005];
  for (int index = 0; index < wordCount; index++) {
    if (std::scanf("%1000000s", buffer) != 1) return 0;
    words[index] = buffer;
  }
  std::sort(words.begin(), words.end());
  for (int index = 0; index < queryCount; index++) {
    if (std::scanf("%1000000s", buffer) != 1) return 0;
    const std::string query = buffer;
    const std::string upper = query + "{";
    std::printf("%d\n", static_cast<int>(
        std::lower_bound(words.begin(), words.end(), upper)
        - std::lower_bound(words.begin(), words.end(), query)));
  }
  return 0;
}
