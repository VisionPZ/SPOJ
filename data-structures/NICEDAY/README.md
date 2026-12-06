# NICEDAY — The day of the competitors (SPOJ)

<https://www.spoj.com/problems/NICEDAY/>

## Problem

Each of `N` contestants gets three ranks (first, second, third competition), all values from 1 to `N` with no ties in any competition. Contestant A is better than B when A's rank is smaller in all three competitions. A contestant is excellent when no other contestant is better than them. Count the excellent contestants.

Input begins with `t` (1 to 10 test cases). Each test case starts with `N` (3 to 100000), followed by `N` lines each with three rank integers. Output one integer per test case.

This table lists the constraints and judge limits.

| item | bound |
|---|---|
| contestants `N` | 3 <= N <= 100000 |
| test cases `t` | 1 <= t <= 10 |
| judge limit | 109 ms, 1536 MB, 10000 B |
| input files | 4 files, 4 s total |

Sample input:

```
1
3
1 2 3
2 3 1
3 1 2
```

Sample output:

```
3
```

Every contestant here is excellent because no single one dominates all three ranks.

## Idea

Sorting by first rank turns a 3D dominance problem into a 2D sweep. After sorting by first rank, a contestant is excellent when no earlier contestant has both smaller second rank AND smaller third rank. A Fenwick tree over second rank stores the smallest third rank seen so far for each prefix: query the prefix up to the current second rank and compare against the current third rank.

Checking every pair directly costs `O(N^2)` time, which exceeds the limit at `N = 100000`.

## Why It Works

1. After sorting by first rank, any contestant with a smaller first rank appears earlier in the loop.
2. The Fenwick tree tracks the minimum third rank among all previously seen contestants whose second rank is at most some value.
3. Querying the prefix `[1..b_i]` gives the smallest third rank among contestants with better first rank and not-worse second rank.
4. If that minimum third rank is smaller than `c_i`, then someone dominates contestant `i` in all three ranks and `i` is not excellent.
5. Updating the tree at position `b_i` with `c_i` ensures later contestants can see this contestant.

This table lists the variables used.

| term | meaning |
|---|---|
| `first` | rank in first competition, used as sort key |
| `secondPos` / `secondRank` | rank in second competition, used as BIT index |
| `thirdPos` / `thirdRank` | rank in third competition, stored as BIT value |
| `bitTree` | Fenwick tree holding minimum third rank per prefix |
| `bitQuery(secondPos)` | minimum third rank among contestants with second rank <= secondPos |
| `excellentCount` | number of contestants with no dominator |

Worked example for the sample `(1,2,3), (2,3,1), (3,1,2)`:

```
sorted by first: (1,2,3), (2,3,1), (3,1,2)

process (1,2,3): query(2) -> INF, 3 < INF -> excellent. update(2,3).
process (2,3,1): query(3) -> min over [1,3] = 3, 1 < 3 -> excellent. update(3,1).
process (3,1,2): query(1) -> INF, 2 < INF -> excellent. update(1,2).
result: 3
```

## Code

**Bulk input with buffered fread and hand digit scanner.** Reads stdin in 2 MiB blocks, skips non-digit bytes, and parses integers by character.
```cc
char readBuffer[1 << 21];
int readPos;
int readSize;

int readChar() {
  while (readPos >= readSize) {
    readSize = fread(readBuffer, 1, sizeof(readBuffer), stdin);
    readPos = 0;
    if (readSize == 0) return -1;
  }
  return readBuffer[readPos++];
}

int readInt() {
  int c;
  while ((c = readChar()) != -1 && c <= ' ');
  int value = 0;
  while (c != -1 && c > ' ') {
    value = value * 10 + (c - '0');
    c = readChar();
  }
  return value;
}
```
Reading in 2 MiB blocks keeps the parse loop fast even on 5 MB inputs. The outer while skips whitespace; the inner while accumulates digits.

**Block output buffer.** Writes all output at once at the end instead of flushing per line.
```cc
char writeBuffer[1 << 20];
int writePos;

void writeInt(int value) {
  if (value == 0) {
    writeBuffer[writePos++] = '0';
  } else {
    char temp[12];
    int tempPos = 0;
    while (value > 0) {
      temp[tempPos++] = '0' + (value % 10);
      value /= 10;
    }
    while (tempPos > 0) writeBuffer[writePos++] = temp[--tempPos];
  }
  writeBuffer[writePos++] = '\n';
}
```
Digit extraction in reverse into a temp buffer, then copied forward. No per-digit syscalls.

**Fenwick tree with minimum queries.** Stores the minimum third rank for each prefix of second ranks.
```cc
void bitUpdate(int pos, int value, int maxIdx) {
  while (pos <= maxIdx) {
    if (value < bitTree[pos]) bitTree[pos] = value;
    pos += pos & -pos;
  }
}

int bitQuery(int pos) {
  int minimum = 1 << 30;
  while (pos > 0) {
    if (bitTree[pos] < minimum) minimum = bitTree[pos];
    pos -= pos & -pos;
  }
  return minimum;
}
```
Standard Fenwick tree where each node tracks the minimum over its range. Initializing with `INF` (a very large number) makes every comparison work.

**Sort by first rank and sweep.**
```cc
struct Contestant {
  int first;
  int second;
  int third;
};

bool contestantOrder(const Contestant &a, const Contestant &b) {
  return a.first < b.first;
}
```
Sorting by first rank turns the 3D check into a 2D sweep over second and third ranks.

**Driver loop.** Reads each test case, sorts, sweeps with BIT, and emits the count.
```cc
for (int idx = 0; idx < contestantCount; ++idx) {
  contestants[idx].first = readInt();
  contestants[idx].second = readInt();
  contestants[idx].third = readInt();
}
std::sort(contestants, contestants + contestantCount, contestantOrder);
for (int idx = 1; idx <= contestantCount; ++idx) {
  bitTree[idx] = 1 << 30;
}
int excellentCount = 0;
for (int idx = 0; idx < contestantCount; ++idx) {
  int secondPos = contestants[idx].second;
  int thirdPos = contestants[idx].third;
  int minimumThird = bitQuery(secondPos);
  if (thirdPos < minimumThird) {
    excellentCount += 1;
  }
  bitUpdate(secondPos, thirdPos, contestantCount);
}
writeInt(excellentCount);
```
The BIT is reset per test case. Sorting costs `O(N log N)`, the sweep costs `O(N log N)`, and the BIT operations each cost `O(log N)`.

## Complexity

This table summarizes time and space per test case of size `N`.

| phase | time | space |
|---|---|---|
| read input | O(N) | O(N) |
| sort by first rank | O(N log N) | O(1) |
| BIT sweep | O(N log N) | O(N) |
| emit answer | O(1) | O(1) |

This table states the overall Big O bounds per test case.

| measure | big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

Direct pairwise comparison takes `O(N^2)` time and would require over 10^10 checks for `N = 100000`. The BIT sweep finishes in tens of milliseconds.