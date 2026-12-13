#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  if (caseCount <= 0) return 0;
  std::vector<int> queries(caseCount);
  int largestQuery = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) return 0;
    if (queries[index] > largestQuery) largestQuery = queries[index];
  }
  if (largestQuery < 1) return 0;
  std::vector<int> sequence(largestQuery);
  sequence[0] = 1;
  int generated = 1;
  int blockIndex = 0;
  int blockSymbol = 2;
  while (generated < largestQuery) {
    int blockLength = sequence[blockIndex];
    for (int repeat = 0; repeat < blockLength && generated < largestQuery; repeat++) {
      sequence[generated] = blockSymbol;
      generated++;
    }
    blockIndex++;
    blockSymbol++;
  }
  for (int index = 0; index < caseCount; index++) {
    std::printf("Case #%d: %d\n", index + 1, sequence[queries[index] - 1]);
  }
  return 0;
}
