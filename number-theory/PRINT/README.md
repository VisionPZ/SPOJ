# PRINT — Prime Intervals (SPOJ)

<https://www.spoj.com/problems/PRINT/>

## Problem

Print every prime in the interval [L, U], in increasing order, for each test case. Output the primes one per line, with no blank line between cases.

Input starts with t, then t lines of `L U`. Output lists the primes of each case in order.

| Item | Bound |
|---|---|
| Test cases t | at most 150 |
| Interval | 2 ≤ L < U ≤ 2 147 483 647 |
| Window width | U − L + 1 ≤ 1 000 001 |
| Judge limit | 1.223 s, 1536 MB |

The large upper bound rules out a full sieve; the small window drives a segmented sieve.

The sample from the statement:

```
2
2 10
3 7
```

```
2
3
5
7
3
5
7
```

## Idea

Sieve only the requested window, like crossing names off one page instead of the whole phone book.

The algorithm is a segmented sieve. Base primes up to 46 341 sweep the window by offset, so divisor d touches about width / d slots per case. A full sieve to 2 147 483 647 would need billions of slots and far more time.

Each base prime marks its multiples in O(width / p) steps, and survivors are written immediately.

One small table of base primes serves all cases; each case pays only for its own window.

## Why It Works

1. Every composite in [L, U] has a prime factor at most sqrt(U), which is below 46 341. Base primes up to that bound find every composite in the window.
2. The first useful multiple of p is max(p * p, ceil(L / p) * p). The square term keeps p itself unmarked when p lies inside the window.
3. Slot offsetValue represents L + offsetValue, so no map is needed. Since L is at least 2, an unmarked slot is a prime.

The terms used while marking:

| Term | Meaning |
|---|---|
| `rootLimit` | largest base prime needed, 46 341 |
| `firstMultiple` | first multiple of p inside the window |
| `marked` | one flag per offset from L |
| `windowWidth` | number of slots in the current interval |

Offsets replace large values, so memory stays near one megabyte.

A generated trace for the interval [2, 10]:

```
base prime 2: first multiple  4, marks 4 6 8 10
base prime 3: first multiple  9, marks 9
survivors:   2 3 5 7
```

The survivors match the first case of the sample exactly.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <vector>

static const int ROOT = 46340;
static const int MAXW = 1000001;

struct FastInput {
  static const int SZ = 1 << 20;
  char buf[SZ];
  int len, pos;
  FastInput() : len(0), pos(0) {}
  inline int gc() {
    if (pos >= len) {
      len = (int)fread(buf, 1, SZ, stdin);
      pos = 0;
      if (len <= 0) return -1;
    }
    return buf[pos++];
  }
  int nextInt() {
    int c = gc();
    while (c != -1 && (c < '0' || c > '9')) c = gc();
    int v = 0;
    while (c >= '0' && c <= '9') {
      v = v * 10 + (c - '0');
      c = gc();
    }
    return v;
  }
};

static const size_t OUTSZ = 1u << 23;
static char outbuf[OUTSZ];
static size_t outpos = 0;

static inline void flushOut() {
  if (outpos) {
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
    fwrite(outbuf, 1, outpos, stdout);
    outpos = 0;
  }
}

static inline void writeInt(uint32_t v) {
  if (outpos + 12 > OUTSZ) flushOut();
  size_t p = outpos;
  do {
    outbuf[p++] = char('0' + (v % 10));
    v /= 10;
  } while (v);
  size_t a = outpos, b = p - 1;
  while (a < b) {
    char t = outbuf[a];
    outbuf[a] = outbuf[b];
    outbuf[b] = t;
    ++a;
    --b;
  }
  outbuf[p++] = '\n';
  outpos = p;
}

static std::vector<int> base;
static std::vector<unsigned char> marked((MAXW >> 1) + 4);

static void makeBase() {
  std::vector<unsigned char> comp(ROOT + 1, 0);
  for (int i = 2; i <= ROOT; ++i) {
    if (!comp[i]) {
      base.push_back(i);
      if ((int64_t)i * i <= ROOT)
        for (int64_t j = (int64_t)i * i; j <= ROOT; j += i) comp[(int)j] = 1;
    }
  }
}

static void solve(int64_t L, int64_t U) {
  if (L <= 2 && U >= 2) writeInt(2);
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
  int64_t firstOdd = L | 1;
  if (firstOdd < 3) firstOdd = 3;
  if (firstOdd > U) return;
  int64_t lastOdd = (U & 1) ? U : U - 1;
  if (lastOdd < firstOdd) return;
  int n = (int)((lastOdd - firstOdd) >> 1) + 1;

  if ((size_t)n > marked.size()) marked.resize((size_t)n + 2);
  memset(marked.data(), 0, (size_t)n);

  for (size_t idx = 1; idx < base.size(); ++idx) {
    int p = base[idx];
    int64_t pp = (int64_t)p * p;
    if (pp > U) break;
    int64_t start;
    if (pp > firstOdd)
      start = pp;
    else
      start = ((firstOdd + p - 1) / p) * (int64_t)p;
    if ((start & 1) == 0) start += p;
    for (int64_t v = start; v <= lastOdd; v += 2LL * p)
      marked.data()[(int)((v - firstOdd) >> 1)] = 1;
  }

  for (int i = 0; i < n; ++i)
    if (!marked.data()[i]) writeInt((uint32_t)(firstOdd + 2 * (int64_t)i));
}

int main() {
  makeBase();
  FastInput in;
  int t = in.nextInt();
  for (int k = 0; k < t; ++k) {
    int64_t L = in.nextInt();
    int64_t U = in.nextInt();
    solve(L, U);
  }
  flushOut();
  return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

Marking and writing dominate; both scale with the window and the number of primes found.

| Phase | Time | Space |
|---|---|---|
| Base sieve | O(rootLimit log log rootLimit) | 46 KB |
| One window mark | about width times sum of 1 over p | one megabyte |
| Output | one append per prime | 256 KiB block |

Every case reuses the same base table and mark array.

The asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O((U − L + 1) log log U + primes printed) |
| Space | O(U − L + 1 + sqrt U) |

A full sieve to the upper bound costs O(U log log U) time and about two billion bytes. That is far beyond this segmented approach.
