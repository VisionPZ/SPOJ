#include <cstdio>

int cutsFor(int length) {
  int cuts = 0;
  int size = 1;
  while (size < length) {
    size *= 2;
    cuts++;
  }
  return cuts;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    int n = 0;
    int m = 0;
    int k = 0;
    if (std::scanf("%d %d %d", &n, &m, &k) != 3) return 0;
    long long pieces = 1LL * n * m * k;
    std::printf("Case #%d: %lld %d\n", index, pieces - 1,
                cutsFor(n) + cutsFor(m) + cutsFor(k));
  }
  return 0;
}
