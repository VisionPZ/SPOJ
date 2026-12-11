#include <cstdio>

int main() {
  long long table[31] = {0};
  table[0] = 1;
  table[2] = 3;
  for (int length = 4; length <= 30; length += 2) {
    table[length] = 4 * table[length - 2] - table[length - 4];
  }
  int length;
  while (std::scanf("%d", &length) == 1 && length != -1) {
    std::printf("%lld\n", length % 2 ? 0 : table[length]);
  }
  return 0;
}
