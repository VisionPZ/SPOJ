#include <cstdio>
#include <algorithm>
using namespace std;
const int maxN = 4005;
int a[maxN], b[maxN], c[maxN], d[maxN];
int leftSums[maxN * maxN], rightSums[maxN * maxN];
int main() {
  int n;
  if (scanf("%d", &n) != 1) return 0;
  for (int i = 0; i < n; ++i) scanf("%d %d %d %d", &a[i], &b[i], &c[i], &d[i]);
  int count = 0;
  for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j) {
      leftSums[count] = a[i] + b[j];
      rightSums[count] = c[i] + d[j];
      ++count;
    }
  sort(rightSums, rightSums + count);
  long long answer = 0;
  for (int i = 0; i < count; ++i) {
    int target = -leftSums[i];
    answer += upper_bound(rightSums, rightSums + count, target) - lower_bound(rightSums, rightSums + count, target);
  }
  printf("%lld\n", answer);
  return 0;
}
