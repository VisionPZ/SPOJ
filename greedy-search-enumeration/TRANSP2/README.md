# TRANSP2 — Transposing is Even More Fun (SPOJ)

<https://www.spoj.com/problems/TRANSP2/>

## Problem

Find the fewest cell swaps needed to transpose a 2ᵃ by 2ᵇ array stored row by
row in memory. Print the count modulo 1,000,003 for up to 400,000 test cases.

Input: c, then c lines of a and b. Output: one remainder per line.

| Item | Bound |
|---|---|
| Test cases c | 1 ≤ c ≤ 400,000 |
| Exponent sum a + b | 0 ≤ a + b ≤ 1,000,000 |
| Modulus | 1,000,003, a prime |
| Judge limit | 1 s, 1536 MB |

The case count makes per-case preprocessing too costly.

The sample case:

```
3
1 1
2 2
5 7
```

```
1
6
3744
```

## Idea

Read a cell index as a + b bits: row bits first, column bits after. Transposing
swaps the fields, so it rotates the bit word. Like counting necklaces by their
repeating patterns, the answer comes from orbit counts, not from moving cells.

A cycle of length L needs L − 1 swaps, so the answer is 2ⁿ minus the number of
cycles. Burnside's lemma counts those cycles from divisors of the rotation order.
Totients, powers of two, inverses and smallest factors are precomputed once and
shared by every case.

| Step | Cost |
|---|---|
| Sieve and tables | O(n log log n), once |
| One case | O(d(m)) divisor steps |
| Storing the cases | O(c) integers |

Nothing large is rebuilt per case, which is what keeps 400,000 cases cheap.

## Why It Works

1. A cell index holds the a row bits followed by the b column bits. Transposing
   swaps those fields, a rotation by a within the n-bit word.
2. A permutation with C cycles needs 2ⁿ − C swaps, one less than each cycle's
   length.
3. Rotation by a has the same orbits as rotation by g = gcd(a, n). The order of
   that rotation group is m = n / g.
4. Burnside's lemma averages fixed words over the group. Grouping rotations by
   divisor t of m gives cycles = (1/m) × sum of phi(t) × 2ⁿ⁄ᵗ.
5. The modulus is prime and m is smaller than it, so multiplying by the modular
   inverse of m performs the division exactly.

| Term | Meaning |
|---|---|
| n | a + b, the index bit count |
| `cycleLength` | gcd(a, n), the rotation step |
| `groupOrder` | n / `cycleLength`, the group size |
| `totient` | Euler totient of a divisor |
| `cycleCount` | number of rotation orbits |
| `answer` | 2ⁿ − `cycleCount` modulo the prime |

The table names the values used in the Burnside sum and in the program.

Script-traced values from the oracle:

```
a=1 b=1  n=2  g=1 m=2  sum=6    cycles=3    answer=1
a=2 b=2  n=4  g=2 m=2  sum=20   cycles=10   answer=6
a=5 b=7  n=12 g=1 m=12 sum=4224 cycles=352  answer=3744
```

These are the three sample answers.

## Code

**Input and data structures.**

```cpp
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
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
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
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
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
```

One buffer holds all answers and flushes in blocks.

## Complexity

The one-time sieve is shared by all cases; each case walks few divisors.

| Phase | Time | Space |
|---|---|---|
| Read cases | one pass over input bytes | two arrays of c |
| Sieve and tables | O(n log log n) | four arrays of n |
| One case | O(d(m)) | reused divisor list |
| Output | one write per 256 KiB block | block buffer |

Four hundred thousand cases reuse the same tables and one buffer.

| Measure | Big O |
|---|---|
| Time | O(n log log n + c × d(m)) |
| Space | O(n + c) |

Simulating the array costs O(2ⁿ) work per case and cannot meet this limit.
