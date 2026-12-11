#include <cstdio>
#include <functional>
#include <queue>
#include <vector>

int main() {
  int taskCount, ruleCount;
  if (std::scanf("%d %d", &taskCount, &ruleCount) != 2) return 0;
  std::vector<std::vector<int>> dependents(taskCount + 1);
  std::vector<int> indegree(taskCount + 1, 0);
  for (int rule = 0; rule < ruleCount; rule++) {
    int target, count;
    if (std::scanf("%d %d", &target, &count) != 2) return 0;
    for (int index = 0; index < count; index++) {
      int source;
      if (std::scanf("%d", &source) != 1) return 0;
      dependents[source].push_back(target);
      indegree[target]++;
    }
  }
  std::priority_queue<int, std::vector<int>, std::greater<int>> available;
  for (int task = 1; task <= taskCount; task++) {
    if (indegree[task] == 0) available.push(task);
  }
  bool first = true;
  while (!available.empty()) {
    const int task = available.top();
    available.pop();
    if (!first) std::printf(" ");
    first = false;
    std::printf("%d", task);
    for (const int next : dependents[task]) {
      if (--indegree[next] == 0) available.push(next);
    }
  }
  std::printf("\n");
  return 0;
}
