#include <cstdio>

static int p(char a, char b) {
  if (a == b) return 1;
  if ((a == 'S' && b == 'P') || (a == 'P' && b == 'R') || (a == 'R' && b == 'S')) return 2;
  return 0;
}

int main() {
  int r, n;
  char s[64];
  if (std::scanf("%d %63s %d", &r, s, &n) != 3) return 0;
  static char f[64][64];
  for (int i = 0; i < n; i++) {
    if (std::scanf("%63s", f[i]) != 1) return 0;
  }
  long long a = 0, b = 0;
  const char *c = "RPS";
  for (int j = 0; j < r; j++) {
    for (int i = 0; i < n; i++) a += p(s[j], f[i][j]);
    int m = 0;
    for (int k = 0; k < 3; k++) {
      int t = 0;
      for (int i = 0; i < n; i++) t += p(c[k], f[i][j]);
      if (t > m) m = t;
    }
    b += m;
  }
  std::printf("%lld\n%lld\n", a, b);
  return 0;
}
