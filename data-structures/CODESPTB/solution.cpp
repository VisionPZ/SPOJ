#include <cstdio>
#include <cstring>

static const int maxValue = 1000000;
static int tree[maxValue + 1];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    std::memset(tree, 0, sizeof(tree));
    long long inversions = 0;
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      int notGreater = 0;
      for (int position = value; position > 0; position -= position & -position) {
        notGreater += tree[position];
      }
      inversions += index - notGreater;
      for (int position = value; position <= maxValue; position += position & -position) {
        tree[position]++;
      }
    }
    std::printf("%lld\n", inversions);
  }
  return 0;
}
