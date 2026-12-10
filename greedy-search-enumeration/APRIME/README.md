# APRIME — Anti-prime Sequences (SPOJ)

<https://www.spoj.com/problems/APRIME/>

## Problem

Arrange every integer from n to m so that each consecutive block of 2 through d numbers sums to a composite. Print the lexicographically first arrangement, or a fixed failure line.

Input holds triples n, m, d until the sentinel 0 0 0. Output is one comma-separated sequence per case.

| Item | Bound |
|---|---|
| Integers | 1 ≤ n < m ≤ 1000 |
| Degree d | 2 ≤ d ≤ 10 |
| Sentinel | 0 0 0 ends input |
| Judge limit | 2.323 s, 1536 MB |

The small value range makes a composite lookup table cheap and the search fast.

The sample from the statement:

```
1 10 2
1 10 3
1 10 5
40 60 7
0 0 0
```

```
1,3,5,4,2,6,9,7,8,10
1,3,5,4,6,2,10,8,7,9
No anti-prime sequence exists.
40,41,43,42,44,46,45,47,48,50,55,53,52,60,56,49,51,59,58,57,54
```

## Idea

Build the arrangement left to right, like placing books and checking each new neighbour and group.

The algorithm is depth-first backtracking with a precomputed composite table. A candidate is accepted when every block ending at it has a composite sum. Each check costs at most d − 1 additions and table reads, so one placement costs O(d).

Testing primality by division for every candidate sum would repeat work. The table covers all sums up to 10 000 once, and each later check is a single array read.

Trying candidates in ascending order makes the first complete sequence lexicographically first.

## Why It Works

1. A new value only creates sums of blocks that end at that value. Blocks entirely to the left were already checked.
2. Each value is at most 1000 and d is at most 10, so any checked sum is at most 10 000. The `composite` table covers every possible sum.
3. A candidate is used exactly once, tracked by `used`. Ascending candidate order means the first full sequence has the smallest possible first value, then the smallest second value, and so on.
4. When no branch completes, the search returns false and the driver prints `No anti-prime sequence exists.`

The terms used in one placement:

| Term | Meaning |
|---|---|
| `composite` | lookup table of non-prime sums up to 10 000 |
| `checkDepth` | number of earlier values needed for a block |
| `windowSum` | sum of a block ending at the candidate |
| `chosen` | values placed so far |

The table removes all division from the inner loop.

A generated trace for n = 1, m = 10, d = 2:

```
place 1: no earlier value, accept
try 2: sum 1+2 = 3 prime, reject
try 3: sum 1+3 = 4 composite, accept
try 2: sum 3+2 = 5 prime, reject
try 4: sum 3+4 = 7 prime, reject
try 5: sum 3+5 = 8 composite, accept
```

The prefix 1,3,5 matches the first sample sequence.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstring>
#include <cctype>

static const int MAXV = 1000;
static const int MAXD = 10;
static const int MAXSUM = MAXD * MAXV;
static const int BUFSIZE = 1 << 18;

static unsigned char composite[MAXSUM + 1];
static int lowBound, highBound, degree, seqLen;
static int chosen[MAXV + 1];
static unsigned char used[MAXV + 1];
static int pref[MAXD + 2];

static char inbuf[BUFSIZE];
static int inLen, inPos;
static char outbuf[BUFSIZE];
static int outLen;

static void flushOut() {
  if (outLen) {
    fwrite(outbuf, 1, outLen, stdout);
    outLen = 0;
  }
}

static void putChar(char c) {
  if (outLen == BUFSIZE) flushOut();
  outbuf[outLen++] = c;
}

static void putInt(int v) {
  char tmp[12];
  int n = 0;
  if (v == 0) {
    putChar('0');
    return;
  }
  while (v > 0) {
    tmp[n++] = char('0' + v % 10);
    v /= 10;
  }
  while (n > 0) putChar(tmp[--n]);
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
}

static int nextInt() {
  while (inPos < inLen) {
    unsigned char c = (unsigned char)inbuf[inPos];
    if (c >= '0' && c <= '9') break;
    inPos++;
  }
  if (inPos >= inLen) return 0;
  int value = 0;
  while (inPos < inLen) {
    unsigned char c = (unsigned char)inbuf[inPos];
    if (c < '0' || c > '9') break;
    value = value * 10 + (c - '0');
    inPos++;
  }
  return value;
}

static bool searchSeq(int pos) {
  if (pos == seqLen) return true;
  int depth = degree - 1;
  if (depth > pos) depth = pos;
  for (int v = lowBound; v <= highBound; ++v) {
    if (used[v]) continue;
    bool ok = true;
    for (int k = 1; k <= depth; ++k) {
      if (!composite[pref[k] + v]) {
        ok = false;
        break;
      }
    }
    if (!ok) continue;
    int oldPref[MAXD + 2];
    memcpy(oldPref, pref, sizeof(pref));
    chosen[pos] = v;
    used[v] = 1;
    for (int k = depth + 1; k >= 2; --k) pref[k] = pref[k - 1] + v;
    pref[1] = v;
    if (searchSeq(pos + 1)) return true;
    memcpy(pref, oldPref, sizeof(pref));
    used[v] = 0;
  }
  return false;
}
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp

int main() {
  memset(composite, 0, sizeof(composite));
  composite[0] = 1;
  composite[1] = 1;
  for (int p = 2; p <= MAXSUM; ++p) {
    if (!composite[p]) {
      int step = p;
      long long m = 1LL * p * p;
      while (m <= MAXSUM) {
        composite[(int)m] = 1;
        m += step;
      }
    }
  }

  inLen = (int)fread(inbuf, 1, BUFSIZE, stdin);
  inPos = 0;

  while (true) {
    int a = nextInt();
    int b = nextInt();
    int c = nextInt();
    if (a == 0 && b == 0 && c == 0) break;
    lowBound = a;
    highBound = b;
    degree = c;
    seqLen = b - a + 1;
    if (seqLen < 0) seqLen = 0;
    memset(used, 0, sizeof(used));
    memset(pref, 0, sizeof(pref));
    if (searchSeq(0)) {
      for (int i = 0; i < seqLen; ++i) {
        if (i) putChar(',');
        putInt(chosen[i]);
      }
      putChar('\n');
    } else {
      static const char fail[] = "No anti-prime sequence exists.\n";
      for (int i = 0; fail[i]; ++i) putChar(fail[i]);
    }
  }
  flushOut();
  return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

The table and the state arrays are shared; the search cost depends on how quickly a sequence is found.

| Phase | Time | Space |
|---|---|---|
| Composite sieve | O(10 000 log log 10 000) | 10 KB |
| One placement | O(d) checks | recursion depth ≤ 1000 |
| One case | exponential worst case, small in practice | none extra |
| Output | one append per value | 256 KiB block |

Each placement rejects a candidate after at most d − 1 table reads.

The asymptotic bounds, with k = m − n + 1:

| Measure | Big O |
|---|---|
| Precompute | O(10 000 log log 10 000) |
| Search worst case | O(k!) |
| Space | O(10 000 + k) |

Trial division at every candidate would replace each table read with a division loop. The shared sieve keeps the inner step constant.
