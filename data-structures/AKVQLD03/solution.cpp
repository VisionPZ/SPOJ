#include <cstdio>
#include <vector>

int main() {
  int employeeCount, queryCount;
  while (std::scanf("%d %d", &employeeCount, &queryCount) == 2) {
    std::vector<long long> tree(employeeCount + 1, 0);
    for (int query = 0; query < queryCount; query++) {
      char operation[8];
      int first, second;
      if (std::scanf("%7s %d %d", operation, &first, &second) != 3) return 0;
      if (operation[0] == 'a') {
        for (int index = first; index <= employeeCount; index += index & -index) {
          tree[index] += second;
        }
      } else {
        if (first > second) {
          int temporary = first;
          first = second;
          second = temporary;
        }
        long long total = 0;
        for (int index = second; index > 0; index -= index & -index) total += tree[index];
        for (int index = first - 1; index > 0; index -= index & -index) total -= tree[index];
        std::printf("%lld\n", total);
      }
    }
  }
  return 0;
}
