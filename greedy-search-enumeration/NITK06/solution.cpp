#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int count;
    if (std::scanf("%d", &count) != 1) return 0;
    std::vector<long long> values(count);
    for (int index = 0; index < count; index++) {
      if (std::scanf("%lld", &values[index]) != 1) return 0;
    }
    bool possible = true;
    for (int index = 0; index + 1 < count; index++) {
      if (values[index] > values[index + 1]) {
        possible = false;
        break;
      }
      values[index + 1] -= values[index];
    }
    if (possible && values[count - 1] != 0) possible = false;
    std::printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}
