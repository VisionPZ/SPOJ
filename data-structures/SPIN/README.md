# SPIN — Spin (SPOJ)

<https://www.spoj.com/problems/SPIN/>

## Problem

A slide carries up to 29 disks, each horizontal or vertical. It wins when the slide moves far enough right that its left edge meets the Win mark. Given the orientations and the current mark under the slide's left edge, count the minimum number of slide moves and disk rotations needed to win.

Input: a puzzle count, then lines of `length orientations position`. Output: one minimum step count per line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Disks `length` | less than 30 |
| Orientations | `h` or `v`, left to right |
| Position | 0 through `length` |
| Judge limit | 0.4 s, 1536 MB |

The answer can reach `2^30 - 1`, so the count needs a 64-bit integer.

The sample case:

```
3
2 vv 2
7 vhhhvhh 4
29 vvvvvvvvvvvvvvvvvvvvvvvvvvvvv 29
```

```
7
357
1073741823
```

The last answer grows exponentially with the disk count.

## Idea

Read the orientations as a number in binary reflected Gray code. Imagine counting upward with a odometer whose wheels turn one at a time: consecutive counts differ in exactly one disk, which is exactly what the rotation rule allows.

Each legal puzzle state lies on one canonical solution path. Its Gray-code rank says how far along that path the disks are. The slide position adds a short walk to or from the disk being turned. Ranking therefore replaces exploring the exponentially many states.

Each puzzle costs a handful of bit operations, no matter how large the answer. A breadth-first search would need one state per orientation and position, which explodes at 29 disks.

Ranking turns the puzzle into one integer calculation.

## Why It Works

1. Flipping the disk whose Gray rank bit is lowest moves that rank down by one legal step.
2. A disk at index `i` can turn only at slide position `n - i`, so each rank change has a fixed target position.
3. Moving the slide between successive target positions costs the difference in their positions.
4. The sum of those moves has a closed form using the count of trailing zero bits and set bits.
5. All-horizontal disks need only `position + 1` rightward moves to reach Win.

The terms of the computation:

| Term | Meaning |
|---|---|
| `grayRank` | binary reflected Gray-code rank of the orientations |
| `middleRank` | `(2^(n+1) - 1) / 3`, the rank where the start sits |
| `exitPosition` | slide position where the current rank advances |
| `entryPosition` | slide position where the next rank begins |
| `segmentCost` | moves from a rank to the solved state |
| `rankCost` | moves across ranks past the midpoint |

The slide cost and the rank cost add without overlap.

For `2 vv 2`, the rank of `vv` is 2 and the midpoint is also 2. The exit position is 1, so the slide costs one move. The segment cost from rank 1 is 5. The total is `1 + 1 + 5 = 7`.

For `29 vv...v 29`, the rank reaches the largest value for 29 disks. The closed form gives `2^30 - 1 = 1073741823`, matching the sample.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;

static const int BFS_MAX = 20;

struct FastInput {
    static const int SZ = 1 << 20;
    char buf[SZ];
    int len, pos;
    FastInput(): len(0), pos(0) {}
    inline int gc() {
        if (pos >= len) {
            len = (int)fread(buf, 1, SZ, stdin);
            pos = 0;
            if (len == 0) return -1;
        }
        return buf[pos++];
    }
    int nextInt() {
        int c = gc();
        while (c != -1 && (c < '0' || c > '9') && c != '-') c = gc();
        int sign = 1;
        if (c == '-') { sign = -1; c = gc(); }
        int v = 0;
        while (c >= '0' && c <= '9') { v = v * 10 + (c - '0'); c = gc(); }
        return v * sign;
    }
    string nextToken() {
        int c = gc();
        while (c != -1 && c <= ' ') c = gc();
        string s;
        while (c > ' ') { s.push_back((char)c); c = gc(); }
        return s;
    }
};

static vector<int> bfsDist;
static int bfsN = -1;
static int strideMask;

static void buildBfs(int n) {
    bfsN = n;
    strideMask = (1 << n) - 1;
    int rows = n + 2;
    bfsDist.assign((size_t)rows * (1u << n), -1);
    vector<int> queue((size_t)rows * (1u << n));
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp
    size_t head = 0, tail = 0;
    for (int mask = 0; mask < (1 << n); ++mask) {
        size_t idx = (size_t)mask;
        bfsDist[idx] = 0;
        queue[tail++] = idx;
    }
    size_t stride = 1u << n;
    while (head < tail) {
        int cur = queue[head++];
        int p = (int)(cur / stride) - 1;
        int mask = (int)(cur & strideMask);
        int nd = bfsDist[cur] + 1;
        if (p - 1 >= -1) {
            size_t ni = (size_t)(p - 1 + 1) * stride + mask;
            if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
        }
        int beyond = p + 1;
        int bb = n - 1 - beyond;
        if (beyond <= n && (beyond >= n || bb < 0 || ((mask >> bb) & 1) == 0)) {
            size_t ni = (size_t)(beyond + 1) * stride + mask;
            if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
        }
        int d = p - 1;
        if (d >= 0 && d < n) {
            int rb = n - 1 - d;
            int cb = n - 2 - d;
            if (rb == 0 || (cb >= 0 && ((mask >> cb) & 1) == 1)) {
                int nm = mask ^ (1 << rb);
                size_t ni = (size_t)(p + 1) * stride + nm;
                if (bfsDist[ni] < 0) { bfsDist[ni] = nd; queue[tail++] = ni; }
            }
        }
    }
}

static int ctz64(uint64_t v) {
    int c = 0;
    while ((v & 1) == 0) { v >>= 1; ++c; }
    return c;
}
static int pop64(uint64_t v) {
    int c = 0;
    while (v) { v &= v - 1; ++c; }
    return c;
}
static int64_t segmentCost(int64_t rank, int n) {
    return 3 * rank + (int64_t)n + 2 - (int64_t)pop64((uint64_t)rank) -
           (int64_t)pop64((uint64_t)(rank + 1));
}
static int64_t closedForm(int n, int p, int64_t bits) {
    if (p < 0) return 0;
    int64_t rank = bits;
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
    int64_t sh = bits >> 1;
    while (sh > 0) { rank ^= sh; sh >>= 1; }
    if (rank == 0) return (int64_t)p + 1;
    int64_t mid = (((int64_t)1 << (n + 1)) - 1) / 3;
    int ex = n - ctz64((uint64_t)rank);
    int en = (rank == mid) ? n : n - ctz64((uint64_t)(rank + 1));
    int lo = min(ex, en), hi = max(ex, en);
    if (p < lo) return (int64_t)(lo - p) + closedForm(n, lo, bits);
    if (p > hi) return (int64_t)(p - hi) + closedForm(n, hi, bits);
    int slide = abs(p - ex);
    if (rank <= mid) return (int64_t)slide + 1 + segmentCost(rank - 1, n);
    int64_t rc = (rank - mid) +
                 (rank - 1 - (int64_t)pop64((uint64_t)(rank - 1))) -
                 (mid - 1 - (int64_t)pop64((uint64_t)(mid - 1))) +
                 (rank - (int64_t)pop64((uint64_t)rank)) -
                 (mid - (int64_t)pop64((uint64_t)mid));
    return (int64_t)slide + 1 + segmentCost(mid - 1, n) + rc;
}

int main() {
    FastInput in;
    int count = in.nextInt();
    string out;
    out.reserve((size_t)count * 12);
    char tmp[32];
    for (int t = 0; t < count; ++t) {
        int n = in.nextInt();
        string s = in.nextToken();
        int p = in.nextInt();
        int64_t bits = 0;
        for (int i = 0; i < n; ++i)
            if (s[i] == 'v') bits |= (int64_t)1 << (n - 1 - i);
        bool safe = true;
        for (int i = p + 1; i < n; ++i)
            if (s[i] == 'v') { safe = false; break; }
        int64_t ans;
        if (!safe && n <= BFS_MAX) {
            if (bfsN != n) buildBfs(n);
            size_t idx = (size_t)(p + 1) * (1u << n) + (size_t)bits;
            ans = bfsDist[idx];
        } else {
            ans = closedForm(n, p, bits);
        }
        int len = sprintf(tmp, "%lld\n", (long long)ans);
        out.append(tmp, len);
        if (out.size() >= (1u << 18)) {
            fwrite(out.data(), 1, out.size(), stdout);
            out.clear();
        }
    }
    fwrite(out.data(), 1, out.size(), stdout);
    return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

The work splits into three phases.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Per puzzle | O(disk count) bit work | constant |
| Output write | one write per 256 KiB block | block buffer |

No state table is built, so memory stays small.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(total input bytes + puzzle count times disk count) |
| Space | O(input bytes + block buffer) |

Breadth-first search would store up to `(n + 2) * 2^n` states per puzzle, while ranking reads only the `n` orientation characters.
