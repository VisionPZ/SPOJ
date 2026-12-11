#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int bushCount, limit;
    if (std::scanf("%d %d", &bushCount, &limit) != 2) return 0;
    std::vector<int> berries(bushCount + 1);
    for (int index = 1; index <= bushCount; index++) {
      if (std::scanf("%d", &berries[index]) != 1) return 0;
    }
    std::vector<std::vector<char>> possible(
        bushCount + 1, std::vector<char>(limit + 1, 0));
    possible[0][0] = 1;
    for (int index = 1; index <= bushCount; index++) {
      const int previous = index - 2 >= 0 ? index - 2 : 0;
      for (int sum = 0; sum <= limit; sum++) {
        possible[index][sum] = possible[index - 1][sum];
        if (sum >= berries[index] && possible[previous][sum - berries[index]]) {
          possible[index][sum] = 1;
        }
      }
    }
    int answer = limit;
    while (answer > 0 && !possible[bushCount][answer]) answer--;
    std::printf("Scenario #%d: %d\n", caseIndex, answer);
  }
  return 0;
}
