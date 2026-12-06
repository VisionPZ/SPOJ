#include <cstdio>
#include <algorithm>
using namespace std;
const int INF = 1 << 28;
int cost[200][200];
int req[1000];
int dp[200][200];
int ndp[200][200];
int main() {
 int tc;
 scanf("%d", &tc);
 while (tc--) {
  int m, n;
  scanf("%d %d", &m, &n);
  for (int i = 0; i < m; ++i)
   for (int j = 0; j < m; ++j)
    scanf("%d", &cost[i][j]);
  for (int i = 0; i < n; ++i) { scanf("%d", &req[i]); --req[i]; }
  for (int i = 0; i < m; ++i)
   for (int j = 0; j < m; ++j)
    dp[i][j] = INF;
  dp[1][2] = cost[0][req[0]];
  dp[0][2] = cost[1][req[0]];
  dp[0][1] = cost[2][req[0]];
  for (int k = 1; k < n; ++k) {
   int prev = req[k - 1];
   int cur = req[k];
   for (int i = 0; i < m; ++i)
    for (int j = 0; j < m; ++j)
     ndp[i][j] = INF;
   for (int a = 0; a < m; ++a) {
    for (int b = 0; b < m; ++b) {
     int v = dp[a][b];
     if (v >= INF) continue;
     if (a == b || a == prev || b == prev) continue;
     int na, nb, nc;
     na = prev; nb = b; nc = a;
     if (na != nb && na != cur && nb != cur) {
      int& t = ndp[na][nb];
      if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
     }
     na = a; nb = prev; nc = b;
     if (na != nb && na != cur && nb != cur) {
      int& t = ndp[na][nb];
      if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
     }
     na = a; nb = b; nc = prev;
     if (na != nb && na != cur && nb != cur) {
      int& t = ndp[na][nb];
      if (v + cost[nc][cur] < t) t = v + cost[nc][cur];
     }
    }
   }
   for (int i = 0; i < m; ++i)
    for (int j = 0; j < m; ++j)
     dp[i][j] = ndp[i][j];
  }
  int ans = INF;
  int last = req[n - 1];
  for (int i = 0; i < m; ++i)
   for (int j = 0; j < m; ++j)
    if (i != j && i != last && j != last && dp[i][j] < ans)
     ans = dp[i][j];
  printf("%d\n", ans);
 }
 return 0;
}