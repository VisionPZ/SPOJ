#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int smallMove, largeMove, towerCount;
  if (std::scanf("%d %d %d", &smallMove, &largeMove, &towerCount) != 3) return 0;
  std::vector<int> towers(towerCount);
  int maximum = 0;
  for (int index = 0; index < towerCount; index++) {
    if (std::scanf("%d", &towers[index]) != 1) return 0;
    maximum = std::max(maximum, towers[index]);
  }
  std::vector<char> winning(maximum + 1, 0);
  for (int coins = 1; coins <= maximum; coins++) {
    bool win = !winning[coins - 1];
    if (!win && coins >= smallMove) win = !winning[coins - smallMove];
    if (!win && coins >= largeMove) win = !winning[coins - largeMove];
    winning[coins] = win;
  }
  for (int index = 0; index < towerCount; index++) {
    std::printf("%c", winning[towers[index]] ? 'A' : 'B');
  }
  std::printf("\n");
  return 0;
}
