#include <cstdio>
#include <vector>

int main() {
  const int limit = 1000000;
  std::vector<int> phi(limit + 1);
  for (int value = 0; value <= limit; value++) phi[value] = value;
  for (int prime = 2; prime <= limit; prime++) {
    if (phi[prime] == prime) {
      for (int multiple = prime; multiple <= limit; multiple += prime) {
        phi[multiple] -= phi[multiple] / prime;
      }
    }
  }
  std::vector<int> depth(limit + 1, 0);
  int maxDepth = 0;
  for (int value = 2; value <= limit; value++) {
    depth[value] = depth[phi[value]] + 1;
    if (depth[value] > maxDepth) maxDepth = depth[value];
  }
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> from(caseCount), to(caseCount), wanted(caseCount);
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d %d %d", &from[index], &to[index], &wanted[index]) != 3) return 0;
  }
  std::vector<long long> answer(caseCount, 0);
  std::vector<int> prefix(limit + 1, 0);
  for (int k = 0; k <= maxDepth; k++) {
    for (int value = 1; value <= limit; value++) {
      prefix[value] = prefix[value - 1] + (depth[value] == k ? 1 : 0);
    }
    for (int index = 0; index < caseCount; index++) {
      if (wanted[index] == k) {
        answer[index] =
            static_cast<long long>(prefix[to[index]]) - prefix[from[index] - 1];
      }
    }
  }
  for (int index = 0; index < caseCount; index++) {
    std::printf("%lld\n", answer[index]);
  }
  return 0;
}
