#include <algorithm>
#include <cstdio>

namespace {

const long long MOD = 1000000000LL;
const int MAXN = 500005;

int n;
long long a[MAXN];
long long minR[MAXN];
long long maxR[MAXN];
long long prefJ[MAXN];
long long prefMin[MAXN];
long long prefMinJ[MAXN];
long long prefMax[MAXN];
long long prefMaxJ[MAXN];
long long prefMM[MAXN];
long long prefMMJ[MAXN];
long long answer = 0;

long long rangeSum(const long long* pref, int lo, int hi) {
  if (lo > hi) return 0;
  long long value = pref[hi] - pref[lo - 1];
  if (value < 0) value += MOD;
  return value;
}

void solve(int l, int r) {
  if (l == r) {
    answer = (answer + (a[l] % MOD) * (a[l] % MOD)) % MOD;
    return;
  }
  int mid = (l + r) >> 1;
  int m = r - mid;
  long long mn = a[mid + 1];
  long long mx = a[mid + 1];
  for (int t = 1; t <= m; t++) {
    long long v = a[mid + t];
    if (v < mn) mn = v;
    if (v > mx) mx = v;
    minR[t] = mn;
    maxR[t] = mx;
  }
  prefJ[0] = 0;
  prefMin[0] = 0;
  prefMinJ[0] = 0;
  prefMax[0] = 0;
  prefMaxJ[0] = 0;
  prefMM[0] = 0;
  prefMMJ[0] = 0;
  for (int t = 1; t <= m; t++) {
    long long jm = (mid + t) % MOD;
    long long mnv = minR[t] % MOD;
    long long mxv = maxR[t] % MOD;
    long long mm = mnv * mxv % MOD;
    prefJ[t] = (prefJ[t - 1] + jm) % MOD;
    prefMin[t] = (prefMin[t - 1] + mnv) % MOD;
    prefMinJ[t] = (prefMinJ[t - 1] + mnv * jm) % MOD;
    prefMax[t] = (prefMax[t - 1] + mxv) % MOD;
    prefMaxJ[t] = (prefMaxJ[t - 1] + mxv * jm) % MOD;
    prefMM[t] = (prefMM[t - 1] + mm) % MOD;
    prefMMJ[t] = (prefMMJ[t - 1] + mm * jm) % MOD;
  }
  int p = 0;
  int q = 0;
  long long minL = a[mid];
  long long maxL = a[mid];
  for (int i = mid; i >= l; i--) {
    if (a[i] < minL) minL = a[i];
    if (a[i] > maxL) maxL = a[i];
    while (p < m && minR[p + 1] >= minL) p++;
    while (q < m && maxR[q + 1] <= maxL) q++;
    long long im1 = (i - 1 + MOD) % MOD;
    long long minLm = minL % MOD;
    long long maxLm = maxL % MOD;
    long long both = minLm * maxLm % MOD;
    if (p <= q) {
      if (p >= 1) {
        long long cnt = p;
        long long term = (rangeSum(prefJ, 1, p) - im1 * cnt % MOD + MOD) % MOD;
        answer = (answer + both * term) % MOD;
      }
      if (q >= p + 1) {
        long long term = (rangeSum(prefMinJ, p + 1, q) -
                          im1 * rangeSum(prefMin, p + 1, q) % MOD + MOD) % MOD;
        answer = (answer + maxLm * term) % MOD;
      }
      if (m >= q + 1) {
        long long term = (rangeSum(prefMMJ, q + 1, m) -
                          im1 * rangeSum(prefMM, q + 1, m) % MOD + MOD) % MOD;
        answer = (answer + term) % MOD;
      }
    } else {
      if (q >= 1) {
        long long cnt = q;
        long long term = (rangeSum(prefJ, 1, q) - im1 * cnt % MOD + MOD) % MOD;
        answer = (answer + both * term) % MOD;
      }
      if (p >= q + 1) {
        long long term = (rangeSum(prefMaxJ, q + 1, p) -
                          im1 * rangeSum(prefMax, q + 1, p) % MOD + MOD) % MOD;
        answer = (answer + minLm * term) % MOD;
      }
      if (m >= p + 1) {
        long long term = (rangeSum(prefMMJ, p + 1, m) -
                          im1 * rangeSum(prefMM, p + 1, m) % MOD + MOD) % MOD;
        answer = (answer + term) % MOD;
      }
    }
  }
  solve(l, mid);
  solve(mid + 1, r);
}

}

int main() {
  if (std::scanf("%d", &n) != 1) return 0;
  for (int i = 0; i < n; i++) {
    if (std::scanf("%lld", &a[i]) != 1) return 0;
  }
  solve(0, n - 1);
  std::printf("%lld\n", answer);
  return 0;
}
