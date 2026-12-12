#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    std::vector<int> frequency(length, 0);
    bool possible = true;
    for (int index = 0; index < length; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      if (value < 0 || value >= length) {
        possible = false;
      } else {
        frequency[value]++;
      }
    }
    for (int left = 0; possible && left < length / 2; left++) {
      if (frequency[left] + frequency[length - 1 - left] != 2) {
        possible = false;
      }
    }
    if (possible && length % 2 == 1 && frequency[length / 2] != 1) {
      possible = false;
    }
    std::printf(possible ? "YES\n" : "NO\n");
  }
  return 0;
}
