#include <cstdio>

static const int maxCount = 20005;
static const int maxLevels = 16;

static int values[maxCount];
static int table[maxLevels][maxCount];
static int logarithm[maxCount];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int count;
    long long rounds;
    if (std::scanf("%d %lld", &count, &rounds) != 2) return 0;
    for (int index = 0; index < count; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    int levels = 1;
    while ((1 << levels) <= count) levels++;
    for (int index = 0; index < count; index++) table[0][index] = values[index];
    for (int level = 1; level < levels; level++) {
      for (int index = 0; index + (1 << level) <= count; index++) {
        table[level][index] = table[level - 1][index] &
                              table[level - 1][index + (1 << (level - 1))];
      }
    }
    logarithm[1] = 0;
    for (int index = 2; index <= count; index++) logarithm[index] = logarithm[index / 2] + 1;
    const int radius = static_cast<int>(rounds < count ? rounds : count);
    const int window = 2 * radius + 1;
    int everything = values[0];
    for (int index = 1; index < count; index++) everything &= values[index];
    for (int index = 0; index < count; index++) {
      int result;
      if (window >= count) {
        result = everything;
      } else {
        int start = ((index - radius) % count + count) % count;
        const int firstLength = count - start < window ? count - start : window;
        const int firstLevel = logarithm[firstLength];
        result = table[firstLevel][start] &
                 table[firstLevel][start + firstLength - (1 << firstLevel)];
        const int rest = window - firstLength;
        if (rest > 0) {
          const int secondLevel = logarithm[rest];
          result &= table[secondLevel][0] & table[secondLevel][rest - (1 << secondLevel)];
        }
      }
      std::printf(index ? " %d" : "%d", result);
    }
    std::printf("\n");
  }
  return 0;
}
