# FRACTION — Sort fractions (SPOJ)

<https://www.spoj.com/problems/FRACTION/>

## Problem

For each order N, report the i-th fraction in the sorted list of reduced fractions between 0 and 1 with denominator at most N.

Input: `t`, then `N M` for each case, then `M` index questions. Output: one `x/y` line per question, in question order.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | at most 15 |
| Order N | 1 to 5000 |
| Questions per case | at most 10000 |
| Judge limit | 2.5 s, 1536 MB |

Order N sets the precomputation cost; the question count sets the lookup cost.

The sample case:

```
1
5 4
1
3
5
8
```

```
0/1
1/4
2/5
2/3
```

## Idea

Build one master sorted list for the largest order, then skip the fractions too large for each smaller order. Think of a sorted deck of cards: every smaller hand is the same deck with some cards removed.

The master list is the Farey sequence. Its neighbor rule produces the next fraction from the previous two in constant time. Each smaller order keeps only entries whose denominator fits. A question then reads one stored entry.

Generating and sorting fractions fresh for every case costs far more arithmetic.

A master list built once turns every later case into one filter pass and direct lookups.

## Why It Works

Four facts make the filter valid.

1. The Farey sequence of order N lists every reduced fraction between 0 and 1 with denominator at most N, sorted by value.
2. Given neighbors `a/b` and `c/d`, the next entry uses `k = (N + b) div d`.
3. The fraction list for order N is a subsequence of the list for any larger order.
4. Filtering by denominator preserves the sorted order, so rank i still finds the i-th entry.

The recurrence terms and their roles:

| Term | Meaning |
|---|---|
| `previousDenominator` | denominator of the entry before the current one |
| `currentDenominator` | denominator of the current entry |
| `(maxOrder + previousDenominator) div currentDenominator` | jump size to the next neighbor |
| `fareyDenominators[position] <= orderLimit` | test that keeps a fraction in this order |

The jump rule needs no gcd test and no sort.

A script trace for order 5:

```
order 5 has 11 fractions
rank  1 -> 0/1
rank  2 -> 1/5
rank  3 -> 1/4
rank  4 -> 1/3
rank  5 -> 2/5
rank  6 -> 1/2
rank  7 -> 3/5
rank  8 -> 2/3
rank  9 -> 3/4
rank 10 -> 4/5
rank 11 -> 1/1
queries 1 3 5 8 -> 0/1 1/4 2/5 2/3
```

Ranks 1, 3, 5 and 8 reproduce the four sample answers.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <string>

using namespace std;

static void appendInt(string &out, int value) {
  char tmp[16];
  int len = 0;
  while (value > 0) {
    tmp[len++] = char('0' + value % 10);
    value /= 10;
  }
  if (len == 0) out.push_back('0');
  while (len > 0) out.push_back(tmp[--len]);
}

struct Case {
  int order;
  int start;
  int count;
};

struct Slot {
  int rank;
  int globalIndex;
};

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
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
      v = v * 10 + (data[pos] - '0');
      ++pos;
    }
    return v;
  };

  int cases = nextInt();
  vector<Case> list(cases);
  vector<int> queries;
  int maxOrder = 1;
  for (int i = 0; i < cases; ++i) {
    int n = nextInt();
    int m = nextInt();
    list[i].order = n;
    list[i].start = int(queries.size());
    list[i].count = m;
    if (n > maxOrder) maxOrder = n;
    for (int j = 0; j < m; ++j) queries.push_back(nextInt());
  }

  vector<uint16_t> fnum, fden;
  fnum.reserve(size_t(maxOrder) * 3);
  fden.reserve(size_t(maxOrder) * 3);
  fnum.push_back(0);
  fden.push_back(1);
  int pn = 0, pd = 1;
  int cn = 1, cd = maxOrder;
  while (cn <= maxOrder) {
    fnum.push_back(uint16_t(cn));
    fden.push_back(uint16_t(cd));
    int k = (maxOrder + pd) / cd;
    int nn = k * cn - pn;
    int nd = k * cd - pd;
    pn = cn; pd = cd; cn = nn; cd = nd;
  }

  const int qtotal = int(queries.size());
  vector<uint16_t> ansNum(qtotal), ansDen(qtotal);
  vector<Slot> pending;

  for (int i = 0; i < cases; ++i) {
    int n = list[i].order;
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
    int qcount = list[i].count;
    int qstart = list[i].start;
    pending.clear();
    pending.reserve(qcount);
    for (int j = 0; j < qcount; ++j)
      pending.push_back(Slot{queries[qstart + j], qstart + j});
    sort(pending.begin(), pending.end(),
         [](const Slot &a, const Slot &b) { return a.rank < b.rank; });

    size_t next = 0;
    if (n == maxOrder) {
      while (next < pending.size()) {
        int idx = pending[next].rank - 1;
        ansNum[pending[next].globalIndex] = fnum[idx];
        ansDen[pending[next].globalIndex] = fden[idx];
        ++next;
      }
    } else {
      int rank = 0;
      for (size_t p = 0; p < fden.size() && next < pending.size(); ++p) {
        if (fden[p] <= n) {
          ++rank;
          while (next < pending.size() && pending[next].rank == rank) {
            ansNum[pending[next].globalIndex] = fnum[p];
            ansDen[pending[next].globalIndex] = fden[p];
            ++next;
          }
        }
      }
    }
  }

  string out;
  out.reserve(size_t(qtotal) * 8 + 16);
  for (int i = 0; i < qtotal; ++i) {
    appendInt(out, ansNum[i]);
    out.push_back('/');
    appendInt(out, ansDen[i]);
    out.push_back('\n');
  }
  fwrite(out.data(), 1, out.size(), stdout);
  return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

The work splits into one master build, one filter per case, and direct lookups.

| Phase | Time | Space |
|---|---|---|
| Input read | one digit pass over all tokens | input bytes |
| Master sequence | one constant-time step per fraction | two arrays of fractions |
| Per case filter | one pass over the master list | two arrays for this order |
| Answers | one lookup per question | output block |
| Final write | one write for the tail | output block |

The master list is shared, so later cases pay only the filter pass.

| Measure | Big O |
|---|---|
| Time | O(N^2) for the master list plus O(t * N^2 + Q) overall |
| Space | O(N^2) for the master list and one filtered list |

Here Q is the total number of questions. Sorting fractions from scratch each case would cost O(t * N^2 log N).
