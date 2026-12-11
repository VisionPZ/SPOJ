#include <cstdio>

static const int limit = 1000000;
static bool cubeFree[limit + 1];
static int rankOf[limit + 1];

int main() {
  for (int value = 1; value <= limit; value++) cubeFree[value] = true;
  for (int base = 2; base * base * base <= limit; base++) {
    const int cube = base * base * base;
    for (int multiple = cube; multiple <= limit; multiple += cube) cubeFree[multiple] = false;
  }
  int running = 0;
  for (int value = 1; value <= limit; value++) {
    if (cubeFree[value]) running++;
    rankOf[value] = running;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    if (!cubeFree[value]) {
      std::printf("Case %d: Not Cube Free\n", index);
    } else {
      std::printf("Case %d: %d\n", index, rankOf[value]);
    }
  }
  return 0;
}
