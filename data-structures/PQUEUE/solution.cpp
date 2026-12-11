#include <cstdio>
#include <deque>
#include <utility>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int jobCount, myPosition;
    if (std::scanf("%d %d", &jobCount, &myPosition) != 2) return 0;
    std::deque<std::pair<int, int>> jobs;
    for (int index = 0; index < jobCount; index++) {
      int priority;
      if (std::scanf("%d", &priority) != 1) return 0;
      jobs.push_back({priority, index});
    }
    int minutes = 0;
    while (true) {
      const std::pair<int, int> front = jobs.front();
      jobs.pop_front();
      bool higherExists = false;
      for (const std::pair<int, int> &job : jobs) {
        if (job.first > front.first) {
          higherExists = true;
          break;
        }
      }
      if (higherExists) {
        jobs.push_back(front);
        continue;
      }
      minutes++;
      if (front.second == myPosition) break;
    }
    std::printf("%d\n", minutes);
  }
  return 0;
}
