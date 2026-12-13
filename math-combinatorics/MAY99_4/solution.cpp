#include <cstdio>

int main() {
  int muffins, friends;
  if (std::scanf("%d %d", &muffins, &friends) != 2) return 0;
  if (friends <= 0 || muffins < friends) {
    std::printf("-1\n");
    return 0;
  }
  const int mod = 10000007;
  static int choose[101][101];
  for (int n = 0; n <= 100; n++) {
    choose[n][0] = 1;
    choose[n][n] = 1;
    for (int k = 1; k < n; k++) {
      choose[n][k] = (choose[n - 1][k - 1] + choose[n - 1][k]) % mod;
    }
  }
  std::printf("%d\n", choose[muffins - 1][friends - 1]);
  return 0;
}
