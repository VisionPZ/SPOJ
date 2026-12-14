#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> queries(caseCount);
  int largest = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) return 0;
    if (queries[index] > largest) largest = queries[index];
  }
  const int mod = 1000000007;
  std::vector<int> ways(largest + 1, 0);
  ways[0] = 1;
  for (int value = 2; value <= largest; value++) {
    long long combined = (ways[value - 1] + ways[value - 2]) % mod;
    ways[value] = static_cast<int>(combined * (value - 1) % mod);
  }
  for (int index = 0; index < caseCount; index++) {
    std::printf("%d\n", ways[queries[index]]);
  }
  return 0;
}
