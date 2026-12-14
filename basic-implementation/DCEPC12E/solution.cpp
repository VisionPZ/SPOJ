#include <cstdio>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<std::vector<long long>> a(n, std::vector<long long>(n, 0));
  std::vector<std::vector<long long>> b(n, std::vector<long long>(n, 0));
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      if (std::scanf("%lld", &a[i][j]) != 1) return 0;
    }
  }
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      if (std::scanf("%lld", &b[i][j]) != 1) return 0;
    }
  }
  std::vector<long long> columnA(n, 0);
  std::vector<long long> rowB(n, 0);
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      columnA[j] += a[i][j];
      rowB[i] += b[i][j];
    }
  }
  long long total = 0;
  for (int k = 0; k < n; k++) total += columnA[k] * rowB[k];
  int q;
  if (std::scanf("%d", &q) != 1) return 0;
  for (int t = 0; t < q; t++) {
    char which;
    int i;
    int j;
    long long value;
    if (std::scanf(" %c %d %d %lld", &which, &i, &j, &value) != 4) return 0;
    if (which == 'A') {
      long long delta = value - a[i][j];
      a[i][j] = value;
      columnA[j] += delta;
      total += delta * rowB[j];
    } else {
      long long delta = value - b[i][j];
      b[i][j] = value;
      rowB[i] += delta;
      total += delta * columnA[i];
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
