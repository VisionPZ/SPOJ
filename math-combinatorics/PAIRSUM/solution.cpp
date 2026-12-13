#include <cstdio>
#include <vector>

using i128 = __int128;

static void print128(i128 value) {
  if (value == 0) {
    std::putchar('0');
    std::putchar('\n');
    return;
  }
  char digits[40];
  int count = 0;
  while (value > 0) {
    digits[count++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  while (count > 0) std::putchar(digits[--count]);
  std::putchar('\n');
}

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<long long> prefix(n + 1, 0);
  std::vector<long long> squares(n + 1, 0);
  for (int index = 0; index < n; index++) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    prefix[index + 1] = prefix[index] + value;
    squares[index + 1] = squares[index] + value * value;
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  while (queryCount--) {
    int u, v;
    if (std::scanf("%d %d", &u, &v) != 2) return 0;
    i128 total = static_cast<i128>(prefix[v + 1] - prefix[u]);
    i128 square = static_cast<i128>(squares[v + 1] - squares[u]);
    print128((total * total + square) / 2);
  }
  return 0;
}
