#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> queries(caseCount);
  int largestQuery = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d", &queries[index]) != 1) return 0;
    if (queries[index] > largestQuery) largestQuery = queries[index];
  }
  std::vector<int> totients(largestQuery + 1);
  for (int number = 0; number <= largestQuery; number++) totients[number] = number;
  for (int primeCandidate = 2; primeCandidate <= largestQuery; primeCandidate++) {
    if (totients[primeCandidate] != primeCandidate) continue;
    for (int multiple = primeCandidate; multiple <= largestQuery; multiple += primeCandidate) {
      totients[multiple] = totients[multiple] / primeCandidate * (primeCandidate - 1);
    }
  }
  std::vector<long long> prefixTotients(largestQuery + 1, 0);
  for (int number = 1; number <= largestQuery; number++) {
    prefixTotients[number] = prefixTotients[number - 1] + totients[number];
  }
  for (int index = 0; index < caseCount; index++) {
    long long totientSum = prefixTotients[queries[index]];
    std::printf("%lld\n", totientSum * totientSum);
  }
  return 0;
}
