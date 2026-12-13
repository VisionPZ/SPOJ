# ACPC11C - Circleland (SPOJ)

<https://www.spoj.com/problems/ACPC11C/>

## Problem

N rooms sit on a cycle, joined by N corridors: corridor Ci connects room Ri and Ri+1 (and CN connects RN and R1) with length Li. You enter at room R1, may walk both directions, and may exit from any room. Visit every room with the least total walking.

Input is T cases, each line `N L1 ... LN`. Output the minimum distance per case.

| item | bound |
|---|---|
| cases T | up to 100 |
| rooms N | 2 to 100000 |
| corridor length | 1 to 1000000 |
| sum of corridors per case | up to 1000000000 |
| judge limit | 2.441 s, 1536 MB, 50000 B source |

Sample:

```
2
5 1 1 1 1 1
7 100 15 20 42 33 15 24
```

Output:

```
4
149
```

## Idea

A walk that visits every room uses a connected set of corridors, so on a cycle it is enough to drop exactly one corridor and cover the remaining path. After dropping corridor k the path has length `total - Lk`; starting at R1 we must reach both of its ends, so the walk costs `total - Lk` plus twice the shorter distance from R1 to an end. With prefix sums `prefix` and `total - prefix - Lk` those two distances are known in O(1), so every candidate corridor is tried in one pass.

## Why It Works

1. Every room must be reached, so the corridors actually walked form a connected spanning subgraph of the cycle: either the whole cycle or the cycle minus one corridor.
2. Walking the whole cycle costs at least `total`, while dropping a corridor next to R1 costs at most `total - L1`, so an optimal walk always drops one corridor k.
3. On the resulting path, covering all rooms means touching both ends; the cheapest way is to walk the full path once and retrace the nearer side from R1, giving `(total - Lk) + min(a, b)` where `a + b = total - Lk` are the two distances from R1 to the ends.
4. Taking the minimum over all k therefore yields the exact optimum.

| term | meaning |
|---|---|
| `total` | sum of all corridor lengths |
| `prefix` | length of corridors before the dropped one |
| `remaining` | length of corridors after the dropped one |

## Code

```cpp
    std::vector<long long> lengths(roomCount);
    long long total = 0;
    for (int index = 0; index < roomCount; index++) {
      if (std::scanf("%lld", &lengths[index]) != 1) return 0;
      total += lengths[index];
    }
```

```cpp
    long long prefix = 0;
    long long best = total * 2;
    for (int index = 0; index < roomCount; index++) {
      long long length = lengths[index];
      long long remaining = total - prefix - length;
      long long candidate = total - length + std::min(prefix, remaining);
      best = std::min(best, candidate);
      prefix += length;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N) per case, O(sum N) overall |
| space | O(N) for the corridor lengths |
