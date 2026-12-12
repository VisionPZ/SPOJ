# HIST2 - Histogram (SPOJ)

<https://www.spoj.com/problems/HIST2/>

## Problem

N unit-width rectangles of distinct heights stand side by side in some permutation. Find the maximum perimeter of the resulting histogram and the number of permutations that reach it. Several test cases per file, terminated by `N = 0`.

| item | bound |
|---|---|
| N | 2 to 15 |
| heights | distinct, 1 to 100 |
| test cases | at most 50 |

Sample:

```
4
1 2 3 4
3
2 6 5
0
```

Output:

```
20 8
24 2
```

## Idea

The perimeter of an arrangement `p` is `2N + p[0] + p[N-1] + sum |p[i] - p[i+1]|`. Read the two end sides as edges to a ground vertex of height 0, and the problem becomes: find the longest Hamiltonian path from ground to ground through all heights, and count the paths reaching that length.

Insert the heights from tallest to shortest. The already placed values form a set of `s` oriented path fragments with `2s` open ends. A new value `x` either starts a fragment, extends one (2s choices), or joins two (s(s-1) ordered choices). Every edge to an already placed taller value contributes `x` to a penalty, and the perimeter is `2N + 2 * sum(heights) - 2 * penalty`, so the task is to minimize the penalty and sum the ways that reach it.

## Why It Works

1. Each rectangle owns a top edge and a bottom edge, giving `2N` fixed units; the remaining sides are the left side of the first bar, the right side of the last bar, and `|p[i] - p[i+1]|` between neighbors.
2. Treating both end sides as edges to a ground vertex of height 0 makes the perimeter `2N` plus the total edge length of one path `0, p[0], ..., p[N-1], 0`.
3. For an edge with endpoints `a < b`, `b - a = a + b - 2a`. Summed over the path, `sum(deg(v) * v) = 2 * sum(heights)` because every bar has degree 2 and ground has height 0, so only `2 * sum of the smaller endpoint of each edge` is left to minimize.
4. When `x` is inserted, all placed values are taller, so each connection it makes adds exactly `x` to that sum; later insertions connect only smaller values and never charge `x` again.
5. The fragment DP enumerates every path structure exactly once: a final single fragment read from one end to the other is exactly one permutation, and multiplying branch counts sums the number of permutations per penalty.

| term | meaning |
|---|---|
| `s` | number of path fragments currently placed |
| `penalty` | sum of the smaller endpoint over all placed edges |
| `ways` | number of fragment structures reaching a penalty |

## Code

```cpp
                if (s >= 1) {
                    long long value = cost + x;
                    long long add = count * (2LL * s);
```

```cpp
                if (s >= 2) {
                    long long value = cost + 2 * x;
                    long long add = count * (1LL * s * (s - 1));
```

```cpp
        std::printf("%d %lld\n", 2 * n + 2 * (int)sum - 2 * (int)penalty[1], ways[1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N^2) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in N per test case |
| space | O(N) counters, independent of the number of cases |
