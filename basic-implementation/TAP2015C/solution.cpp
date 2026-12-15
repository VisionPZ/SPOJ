#include <cstdio>

int main() {
  int n, s, j, d;
  static char record[100005];
  while (std::scanf("%d %d %d %d", &n, &s, &j, &d) == 4) {
    if (std::scanf("%100000s", record) != 1) {
      return 0;
    }
    int aSets = 0, bSets = 0;
    int aGames = 0, bGames = 0;
    for (int i = 0; i < n; i++) {
      if (record[i] == 'A') {
        aGames++;
      } else {
        bGames++;
      }
      if (aGames >= j && aGames - bGames >= d) {
        aSets++;
        aGames = 0;
        bGames = 0;
      } else if (bGames >= j && bGames - aGames >= d) {
        bSets++;
        aGames = 0;
        bGames = 0;
      }
      if (aSets == s || bSets == s) {
        break;
      }
    }
    std::printf("%d %d\n", aSets, bSets);
  }
  return 0;
}
