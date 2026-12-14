#include <cstdio>

long long countAtMost(const int* mask, int cols, int limit) {
  if (limit < 0) return 0;
  int counts[26] = {0};
  int distinct = 0;
  int left = 0;
  long long total = 0;
  for (int right = 0; right < cols; right++) {
    int add = mask[right];
    while (add) {
      int bit = add & -add;
      int index = __builtin_ctz(static_cast<unsigned>(bit));
      if (counts[index] == 0) distinct++;
      counts[index]++;
      add ^= bit;
    }
    while (distinct > limit) {
      int remove = mask[left];
      while (remove) {
        int bit = remove & -remove;
        int index = __builtin_ctz(static_cast<unsigned>(bit));
        counts[index]--;
        if (counts[index] == 0) distinct--;
        remove ^= bit;
      }
      left++;
    }
    total += right - left + 1;
  }
  return total;
}

int main() {
  int rows, cols, k;
  if (std::scanf("%d %d %d", &rows, &cols, &k) != 3) return 0;
  static int cell[100][100];
  char line[128];
  for (int r = 0; r < rows; r++) {
    if (std::scanf("%127s", line) != 1) return 0;
    for (int c = 0; c < cols; c++) cell[r][c] = line[c] - 'A';
  }
  long long answer = 0;
  for (int top = 0; top < rows; top++) {
    int mask[100] = {0};
    for (int bottom = top; bottom < rows; bottom++) {
      for (int c = 0; c < cols; c++) mask[c] |= 1 << cell[bottom][c];
      answer += countAtMost(mask, cols, k) - countAtMost(mask, cols, k - 1);
    }
  }
  std::printf("%lld\n", answer);
  return 0;
}
