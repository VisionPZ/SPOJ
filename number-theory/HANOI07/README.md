# HANOI07 — Building the Tower (SPOJ)

<https://www.spoj.com/problems/HANOI07/>

## Problem

Count towers of H levels that start with M cubes at the bottom and change by one cube per level. Every level stays positive and the tower uses at most N cubes.

Input starts with t, then t lines of `N H M`. Output one count per line, using 64-bit integers.

| Item | Bound |
|---|---|
| Test cases t | fewer than 1002 |
| Cubes available N | at most 32 767 |
| Height H | at most 60 |
| Bottom cubes M | at most 10 |
| Judge limit | 1 s, 1536 MB |

The tiny ranges of H and M allow one complete table; each query then costs one lookup.

The sample from the statement:

```
2
7 3 2
22 5 4
```

```
2
10
```

The statement also lists the two towers 2-1-2 and 2-3-2 for the first case.

## Idea

Chart every possible staircase route once, then read off the routes that fit the cube budget.

The algorithm is a precomputed dynamic-programming table. A tower is a walk of H levels with steps of plus or minus one. The largest possible cube total is 2 370, so every answer lives in a small table indexed by height, bottom size, and total.

A query costs O(1) after the table is built. Enumerating all walks for each query would cost O(2^(H−1)) per case and fail at H = 60.

One table serves all test cases, including the maximum count of 1001.

## Why It Works

1. Level sizes are positive integers and change by one. After h levels, the count lies between 1 and M + h − 1, never above 69.
2. The largest total uses the all-up path starting from M = 10. That total is 10 + 11 + ... + 69 = 2 370, so `maxTotalCubes` caps every sum.
3. Counting paths by their exact total gives `exactWays`. A prefix sum over totals gives the number of towers using at most N cubes, so any larger N uses the capped answer.

The terms used by the table:

| Term | Meaning |
|---|---|
| `prefixWays` | number of towers with total at most a given sum |
| `maxCountAt` | largest cube count reachable at a given level |
| `maxSumAt` | largest total reachable at a given level |
| `cappedLimit` | min of N and 2 370, used as the lookup index |

The cap keeps the answer correct even when N exceeds every possible tower total.

A generated trace of the first case:

```
height 1: size 2, total  2, path 2
height 2: size 1, total  3, path 2-1
height 3: size 2, total  5, path 2-1-2   kept
height 2: size 3, total  5, path 2-3
height 3: size 2, total  7, path 2-3-2   kept
height 3: size 4, total  9, path 2-3-4   too many cubes
```

Two paths fit the budget of 7 cubes, which matches the sample.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>

static const int MAXH = 60;
static const int MAXM = 10;
static const int MAXC = 69;
static const int MAXS = 2370;
static const int SS = MAXS + 1;
static const int CS = MAXC + 2;
static const int BS = MAXM + 1;

static int64_t *tableWays;

static inline int maxCount(int lev, int bot) {
  int r = bot + lev - 1;
  return r > MAXC ? MAXC : r;
}

static inline int maxSum(int lev, int bot) {
  int r = lev * bot + lev * (lev - 1) / 2;
  return r > MAXS ? MAXS : r;
}

static void precompute() {
  size_t cells = (size_t)(MAXH + 1) * BS * SS;
  tableWays = (int64_t *)calloc(cells, sizeof(int64_t));

  size_t plane = (size_t)CS * SS;
  int64_t *cur = (int64_t *)calloc(plane, sizeof(int64_t));
  int64_t *nxt = (int64_t *)calloc(plane, sizeof(int64_t));

  for (int bot = 1; bot <= MAXM; ++bot) {
    memset(cur, 0, plane * sizeof(int64_t));
    cur[(size_t)bot * SS + bot] = 1;
    tableWays[((size_t)1 * BS + bot) * SS + bot] = 1;

    for (int lev = 2; lev <= MAXH; ++lev) {
      int nc = maxCount(lev, bot);
      int ns = maxSum(lev, bot);
      int pc = maxCount(lev - 1, bot);
      int ps = maxSum(lev - 1, bot);

      for (int c = 1; c <= nc; ++c)
        memset(nxt + (size_t)c * SS, 0, (size_t)(ns + 1) * sizeof(int64_t));

      for (int c = 1; c <= pc; ++c) {
        const int64_t *row = cur + (size_t)c * SS;
        for (int s = 0; s <= ps; ++s) {
          int64_t w = row[s];
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
          if (!w) continue;
          int up = c + 1;
          if (up <= nc) {
            int t = s + up;
            if (t <= ns) nxt[(size_t)up * SS + t] += w;
          }
          int dn = c - 1;
          if (dn >= 1) {
            int t = s + dn;
            if (t <= ns) nxt[(size_t)dn * SS + t] += w;
          }
        }
      }

      int64_t *tmp = cur;
      cur = nxt;
      nxt = tmp;

      size_t off = ((size_t)lev * BS + bot) * SS;
      for (int s = 0; s <= ns; ++s) {
        int64_t sum = 0;
        for (int c = 1; c <= nc; ++c) sum += cur[(size_t)c * SS + s];
        tableWays[off + s] = sum;
      }
    }
  }
  free(cur);
  free(nxt);

  for (int h = 0; h <= MAXH; ++h) {
    for (int b = 0; b <= MAXM; ++b) {
      size_t off = ((size_t)h * BS + b) * SS;
      int64_t run = 0;
      for (int s = 0; s <= MAXS; ++s) {
        run += tableWays[off + s];
        tableWays[off + s] = run;
      }
    }
  }
}

struct FastInput {
  static const int SZ = 1 << 16;
  char buf[SZ];
  int len, pos;
  FastInput() : len(0), pos(0) {}
  inline int gc() {
    if (pos >= len) {
      len = (int)fread(buf, 1, SZ, stdin);
      pos = 0;
      if (len <= 0) return -1;
    }
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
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

static const size_t OUTSZ = 1u << 20;
static char outbuf[OUTSZ];
static size_t outpos = 0;

static inline void writeLong(int64_t v) {
  char tmp[24];
  int n = 0;
  do {
    tmp[n++] = char('0' + (v % 10));
    v /= 10;
  } while (v);
  if (outpos + (size_t)n + 1 > OUTSZ) {
    fwrite(outbuf, 1, outpos, stdout);
    outpos = 0;
  }
  while (n) outbuf[outpos++] = tmp[--n];
  outbuf[outpos++] = '\n';
}

int main() {
  precompute();
  FastInput in;
  int t = in.nextInt();
  for (int k = 0; k < t; ++k) {
    int N = in.nextInt();
    int H = in.nextInt();
    int M = in.nextInt();
    int lim = N < MAXS ? N : MAXS;
    if (lim < 0) lim = 0;
    int h = H > MAXH ? MAXH : H;
    int m = M > MAXM ? MAXM : M;
    if (h < 0) h = 0;
    if (m < 0) m = 0;
    writeLong(tableWays[((size_t)h * BS + m) * SS + lim]);
  }
  fwrite(outbuf, 1, outpos, stdout);
  return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

The table is built once; each query is a single lookup.

| Phase | Time | Space |
|---|---|---|
| Path table | O(maxHeight * maxLevelCubes * maxTotalCubes) | two rolling arrays |
| Prefix sums | O(maxHeight * maxBottom * maxTotalCubes) | one flat table |
| One query | O(1) | none |

The table cost is fixed by the 60, 10, and 2 370 caps.

The asymptotic bounds, with H ≤ 60 and M ≤ 10:

| Measure | Big O |
|---|---|
| Precompute time | O(H * (H + M) * H^2) |
| Query time | O(1) |
| Space | O(H * M * H^2) |

Enumerating every walk would cost O(2^(H−1)) per case. This table is shared by all cases.
