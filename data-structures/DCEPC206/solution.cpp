#include <cstdio>
#include <cstring>

static const int limit = 1000001;
static long long tree[limit + 2];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int stairCount;
    if (std::scanf("%d", &stairCount) != 1) return 0;
    std::memset(tree, 0, sizeof(tree));
    long long answer = 0;
    for (int index = 0; index < stairCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      const int position = value + 1;
      long long smaller = 0;
      for (int cursor = position - 1; cursor > 0; cursor -= cursor & -cursor) {
        smaller += tree[cursor];
      }
      answer += smaller;
      for (int cursor = position; cursor <= limit + 1; cursor += cursor & -cursor) {
        tree[cursor] += value;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
