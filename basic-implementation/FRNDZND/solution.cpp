#include <cstdio>
#include <vector>

int main() {
  int n, q;
  if (std::scanf("%d %d", &n, &q) != 2) return 0;
  std::vector<long long> values(n);
  for (int index = 0; index < n; index++) {
    if (std::scanf("%lld", &values[index]) != 1) return 0;
  }
  for (int index = 0; index < q; index++) {
    int left, right;
    if (std::scanf("%d %d", &left, &right) != 2) return 0;
    std::printf("%lld\n", left == right ? values[left - 1] : 0LL);
  }
  return 0;
}
