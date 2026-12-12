#include <cstdio>
#include <functional>
#include <queue>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    std::priority_queue<int> lower;
    std::priority_queue<int, std::vector<int>, std::greater<int>> upper;
    while (true) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      if (value == 0) break;
      if (value == -1) {
        std::printf("%d\n", lower.top());
        lower.pop();
        if (upper.size() > lower.size()) {
          lower.push(upper.top());
          upper.pop();
        }
      } else {
        if (lower.empty() || value <= lower.top()) {
          lower.push(value);
        } else {
          upper.push(value);
        }
        if (lower.size() > upper.size() + 1) {
          upper.push(lower.top());
          lower.pop();
        } else if (upper.size() > lower.size()) {
          lower.push(upper.top());
          upper.pop();
        }
      }
    }
  }
  return 0;
}
