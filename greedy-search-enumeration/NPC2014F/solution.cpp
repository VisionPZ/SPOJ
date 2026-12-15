#include <cstdio>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  static char field[100005];
  if (std::scanf("%100000s", field) != 1) return 0;
  int k;
  if (std::scanf("%d", &k) != 1) return 0;
  int need[26] = {0};
  for (int index = 0; index < k; index++) {
    int amount;
    char type;
    if (std::scanf("%d %c", &amount, &type) != 2) return 0;
    int slot = type - 'a';
    if (amount > need[slot]) need[slot] = amount;
  }
  int unsatisfied = 0;
  for (int slot = 0; slot < 26; slot++) {
    if (need[slot] > 0) unsatisfied++;
  }
  int count[26] = {0};
  int left = 0;
  int best = n + 1;
  for (int right = 0; right < n; right++) {
    int slot = field[right] - 'a';
    count[slot]++;
    if (need[slot] > 0 && count[slot] == need[slot]) unsatisfied--;
    while (unsatisfied == 0) {
      int length = right - left + 1;
      if (length < best) best = length;
      int out = field[left] - 'a';
      count[out]--;
      if (need[out] > 0 && count[out] == need[out] - 1) unsatisfied++;
      left++;
    }
  }
  if (best > n) {
    std::printf("Andy rapopo\n");
  } else {
    std::printf("%d\n", best);
  }
  return 0;
}
