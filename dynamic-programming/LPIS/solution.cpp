#include <cstdio>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<int> best(1000002, 0);
  int answer = 0;
  for (int i = 0; i < n; i++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    int length = best[value - 1] + 1;
    if (length > best[value]) best[value] = length;
    if (length > answer) answer = length;
  }
  std::printf("%d\n", answer);
  return 0;
}
