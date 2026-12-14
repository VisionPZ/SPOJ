#include <cstdio>
#include <vector>

int main() {
  const int outputModulus = 5000011;
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> answers;
  answers.reserve(caseCount);
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int rowLength;
    int requiredGirls;
    if (std::scanf("%d %d", &rowLength, &requiredGirls) != 2) return 0;
    std::vector<int> blockedWays(rowLength + 1);
    std::vector<int> blockedPrefix(rowLength + 1);
    int freeWays = 1;
    blockedWays[0] = 1;
    blockedPrefix[0] = 1;
    for (int position = 1; position <= rowLength; position++) {
      int windowIndex = position - 1 - requiredGirls;
      long long ways = 1;
      if (windowIndex >= 0) ways += blockedPrefix[windowIndex];
      blockedWays[position] = static_cast<int>(ways % outputModulus);
      blockedPrefix[position] =
          (blockedPrefix[position - 1] + blockedWays[position]) % outputModulus;
      freeWays = (freeWays + blockedWays[position - 1]) % outputModulus;
    }
    answers.push_back(freeWays);
  }
  for (int answer : answers) std::printf("%d\n", answer);
  return 0;
}
