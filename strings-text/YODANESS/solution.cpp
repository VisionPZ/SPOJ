#include <cstdio>
#include <string>
#include <unordered_map>
#include <vector>

static int tree[30005];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int wordCount;
    if (std::scanf("%d", &wordCount) != 1) return 0;
    std::vector<std::string> yoda(wordCount);
    char buffer[32];
    for (int index = 0; index < wordCount; index++) {
      if (std::scanf("%31s", buffer) != 1) return 0;
      yoda[index] = buffer;
    }
    std::unordered_map<std::string, int> normalPosition;
    normalPosition.reserve(wordCount * 2);
    for (int index = 0; index < wordCount; index++) {
      if (std::scanf("%31s", buffer) != 1) return 0;
      normalPosition[buffer] = index + 1;
    }
    for (int index = 0; index <= wordCount; index++) tree[index] = 0;
    long long inversions = 0;
    for (int index = 0; index < wordCount; index++) {
      const int position = normalPosition[yoda[index]];
      int notGreater = 0;
      for (int cursor = position; cursor > 0; cursor -= cursor & -cursor) {
        notGreater += tree[cursor];
      }
      inversions += index - notGreater;
      for (int cursor = position; cursor <= wordCount; cursor += cursor & -cursor) {
        tree[cursor]++;
      }
    }
    std::printf("%lld\n", inversions);
  }
  return 0;
}
