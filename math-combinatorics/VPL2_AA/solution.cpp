#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    int initial, observed, elapsed, target;
    if (std::scanf("%d %d %d %d", &initial, &observed, &elapsed, &target) != 4)
      return 0;
    double answer = 0.0;
    if (initial != observed) {
      answer = elapsed * std::log(static_cast<double>(target) / initial) /
               std::log(static_cast<double>(observed) / initial);
    }
    std::printf("Scenario #%d: %.2f\n", index, answer);
  }
  return 0;
}
