#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int scenario = 1; scenario <= caseCount; scenario++) {
    int employeeCount;
    int relationCount;
    if (std::scanf("%d %d", &employeeCount, &relationCount) != 2) return 0;
    std::vector<std::vector<int>> below(employeeCount);
    std::vector<int> waiting(employeeCount, 0);
    for (int index = 0; index < relationCount; index++) {
      int lower;
      int higher;
      if (std::scanf("%d %d", &lower, &higher) != 2) return 0;
      below[higher].push_back(lower);
      waiting[lower]++;
    }
    std::vector<int> rank(employeeCount, 1);
    std::queue<int> ready;
    for (int employee = 0; employee < employeeCount; employee++) {
      if (waiting[employee] == 0) ready.push(employee);
    }
    while (!ready.empty()) {
      int current = ready.front();
      ready.pop();
      for (int next : below[current]) {
        rank[next] = std::max(rank[next], rank[current] + 1);
        waiting[next]--;
        if (waiting[next] == 0) ready.push(next);
      }
    }
    std::vector<std::vector<int>> byRank(employeeCount + 1);
    for (int employee = 0; employee < employeeCount; employee++) {
      byRank[rank[employee]].push_back(employee);
    }
    std::printf("Scenario #%d:\n", scenario);
    for (int level = 1; level <= employeeCount; level++) {
      for (int employee : byRank[level]) {
        std::printf("%d %d\n", level, employee);
      }
    }
  }
  return 0;
}
