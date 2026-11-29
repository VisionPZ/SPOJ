#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <string>

using namespace std;

static const int MOD = 1000003;

static void appendInt(string &out, int value) {
  char tmp[16];
  int len = 0;
  if (value == 0) {
    out.push_back('0');
    return;
  }
  while (value > 0) {
    tmp[len++] = char('0' + value % 10);
    value /= 10;
  }
  while (len > 0) out.push_back(tmp[--len]);
}

int main() {
  static char chunk[1 << 20];
  string data;
  size_t got;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) data.append(chunk, got);

  size_t pos = 0;
  const size_t total = data.size();
  auto nextInt = [&]() -> int {
    while (pos < total && (data[pos] < '0' || data[pos] > '9')) ++pos;
    int v = 0;
    while (pos < total && data[pos] >= '0' && data[pos] <= '9') {
      v = v * 10 + (data[pos] - '0');
      ++pos;
    }
    return v;
  };

  int cases = nextInt();
  vector<int> sums(cases), orders(cases);
  int maxSum = 0;
  for (int i = 0; i < cases; ++i) {
    int a = nextInt();
    int b = nextInt();
    int n = a + b;
    sums[i] = n;
    if (n == 0) { orders[i] = 0; continue; }
    int g = a;
    int r = n;
    while (r != 0) { int t = g % r; g = r; r = t; }
    orders[i] = n / g;
    if (n > maxSum) maxSum = n;
  }

  vector<uint64_t> keys(cases);
  for (int i = 0; i < cases; ++i)
    keys[i] = (uint64_t(uint32_t(sums[i])) << 20) | uint32_t(orders[i]);

  vector<uint64_t> uniqueKeys = keys;
  sort(uniqueKeys.begin(), uniqueKeys.end());
  uniqueKeys.erase(unique(uniqueKeys.begin(), uniqueKeys.end()), uniqueKeys.end());

  vector<int> answer(uniqueKeys.size(), 0);

  if (maxSum > 0) {
    vector<int> phi(maxSum + 1), spf(maxSum + 1), pow2(maxSum + 1), inv(maxSum + 1);
    for (int i = 0; i <= maxSum; ++i) phi[i] = i;
    pow2[0] = 1;
    for (int i = 1; i <= maxSum; ++i) pow2[i] = (pow2[i - 1] << 1) % MOD;
    inv[1] = 1;
    for (int i = 2; i <= maxSum; ++i)
      inv[i] = MOD - int(int64_t(MOD / i) * inv[MOD % i] % MOD);
    for (int p = 2; p <= maxSum; ++p) {
      if (spf[p] == 0) {
        spf[p] = p;
        for (int j = p; j <= maxSum; j += p) {
          if (j > p && spf[j] == 0) spf[j] = p;
          phi[j] = phi[j] / p * (p - 1);
        }
      }
    }
    spf[1] = 1;

    vector<int> divisors;
    divisors.reserve(256);
    for (size_t idx = 0; idx < uniqueKeys.size(); ++idx) {
      int n = int(uniqueKeys[idx] >> 20);
      int m = int(uniqueKeys[idx] & 0xFFFFF);
      if (m == 0) continue;
      divisors.clear();
      divisors.push_back(1);
      int rest = m;
      while (rest > 1) {
        int p = spf[rest];
        int power = 1;
        while (rest % p == 0) { rest /= p; power *= p; }
        int oldLen = int(divisors.size());
        int mul = 1;
        while (mul < power) {
          mul *= p;
          for (int i = 0; i < oldLen; ++i) divisors.push_back(divisors[i] * mul);
        }
      }
      uint64_t sum = 0;
      for (int d : divisors) sum += uint64_t(phi[d]) * uint64_t(pow2[n / d]);
      int cycles = int((sum % MOD) * uint64_t(inv[m]) % MOD);
      int res = pow2[n] - cycles;
      if (res < 0) res += MOD;
      answer[idx] = res;
    }
  }

  string out;
  out.reserve(size_t(cases) * 8);
  for (int i = 0; i < cases; ++i) {
    size_t idx = size_t(lower_bound(uniqueKeys.begin(), uniqueKeys.end(), keys[i]) - uniqueKeys.begin());
    appendInt(out, answer[idx]);
    out.push_back('\n');
  }
  fwrite(out.data(), 1, out.size(), stdout);
  return 0;
}
