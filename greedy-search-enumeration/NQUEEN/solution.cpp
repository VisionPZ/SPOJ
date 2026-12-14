#include <cstdio>

namespace {

int n;
int placed[50];
unsigned long long columns;
unsigned __int128 diagonalUp;
unsigned __int128 diagonalDown;
unsigned long long full;

bool search(int done) {
  if (done == n) return true;
  int pick = -1;
  unsigned long long options = 0;
  int fewest = n + 1;
  for (int row = 0; row < n; ++row) {
    if (placed[row] != 0) continue;
    const unsigned __int128 blocked =
        static_cast<unsigned __int128>(columns) | (diagonalUp >> row) |
        (diagonalDown >> (n - 1 - row));
    const unsigned long long mask =
        static_cast<unsigned long long>(~blocked) & full;
    const int count = __builtin_popcountll(mask);
    if (count < fewest) {
      fewest = count;
      pick = row;
      options = mask;
      if (count == 0) break;
    }
  }
  if (fewest == 0) return false;
  while (options != 0) {
    const unsigned long long bit = options & (~options + 1);
    options ^= bit;
    const unsigned __int128 wide = bit;
    columns |= bit;
    diagonalUp |= wide << pick;
    diagonalDown |= wide << (n - 1 - pick);
    placed[pick] = static_cast<int>(__builtin_ctzll(bit)) + 1;
    if (search(done + 1)) return true;
    columns ^= bit;
    diagonalUp ^= wide << pick;
    diagonalDown ^= wide << (n - 1 - pick);
    placed[pick] = 0;
  }
  return false;
}

}

int main() {
  while (std::scanf("%d", &n) == 1) {
    columns = 0;
    diagonalUp = 0;
    diagonalDown = 0;
    full = (1ULL << n) - 1;
    for (int row = 0; row < n; ++row) placed[row] = 0;
    int fixed = 0;
    for (int row = 0; row < n; ++row) {
      int column = 0;
      if (std::scanf("%d", &column) != 1) return 0;
      if (column != 0) {
        const unsigned long long bit = 1ULL << (column - 1);
        const unsigned __int128 wide = bit;
        placed[row] = column;
        columns |= bit;
        diagonalUp |= wide << row;
        diagonalDown |= wide << (n - 1 - row);
        ++fixed;
      }
    }
    search(fixed);
    for (int row = 0; row < n; ++row) {
      if (row == 0) {
        std::printf("%d", placed[row]);
      } else {
        std::printf(" %d", placed[row]);
      }
    }
    std::printf("\n");
  }
  return 0;
}
