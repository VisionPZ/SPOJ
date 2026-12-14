#include <algorithm>
#include <cstdio>
#include <cstring>

static const int MAX_WORD = 1000;
static int table[MAX_WORD + 2][MAX_WORD + 2];
static char firstWord[MAX_WORD + 1];
static char secondWord[MAX_WORD + 1];

int main() {
  while (std::scanf("%1000s %1000s", firstWord, secondWord) == 2) {
    if (firstWord[0] == '*' && secondWord[0] == '*') break;
    int n = static_cast<int>(std::strlen(firstWord));
    int m = static_cast<int>(std::strlen(secondWord));
    int inf = n + m;
    table[0][0] = inf;
    for (int i = 0; i <= n; i++) {
      table[i + 1][0] = inf;
      table[i + 1][1] = i;
    }
    for (int j = 0; j <= m; j++) {
      table[0][j + 1] = inf;
      table[1][j + 1] = j;
    }
    int lastInFirst[26] = {0};
    for (int i = 1; i <= n; i++) {
      int lastInSecond = 0;
      for (int j = 1; j <= m; j++) {
        int i1 = lastInFirst[secondWord[j - 1] - 'a'];
        int j1 = lastInSecond;
        int cost = 1;
        if (firstWord[i - 1] == secondWord[j - 1]) {
          cost = 0;
          lastInSecond = j;
        }
        int best = table[i][j] + cost;
        best = std::min(best, table[i + 1][j] + 1);
        best = std::min(best, table[i][j + 1] + 1);
        best = std::min(best, table[i1][j1] + (i - i1 - 1) + 1 + (j - j1 - 1));
        table[i + 1][j + 1] = best;
      }
      lastInFirst[firstWord[i - 1] - 'a'] = i;
    }
    std::printf("%d\n", table[n + 1][m + 1]);
  }
  return 0;
}
