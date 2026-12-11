# CLOPPAIR - Closest Point Pair (SPOJ)

<https://www.spoj.com/problems/CLOPPAIR/>

## Problem

Given N points (N up to 50000, coordinates within 10^6), find the pair with the smallest Euclidean distance and print their 0-based indices (a < b) and the distance with 6 decimals. The closest pair is unique.

| item | bound |
|---|---|
| N | 2 to 50000 |
| coordinates | -10^6 to 10^6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
0 0
0 1
100 45
2 3
9 9
```

Output:

```
0 1 1.000000
```

## Idea

Sort the points by x, sweep them, and keep an ordered set of recent points keyed by y. Before inserting a point, compare it with the set entries whose y lies within the current best distance window, and drop points whose x is too far behind. The current best shrinks the window, giving the classic O(n log n) algorithm.

## Why It Works

1. Any pair closer than the current best must have both points within the best distance in x and in y, so it is never pruned.
2. The set is ordered by y, so only a contiguous window of entries can be candidates.
3. Each insertion and removal is O(log n), so the whole sweep is O(n log n).
4. Squared distances are compared exactly in 64-bit integers, and only the final root is rounded.

| term | meaning |
|---|---|
| `points` | sorted by x |
| `active` | set of (y, position) within the x window |
| `best` | smallest squared distance so far |

## Code

```cpp
    for (auto entry = (best >= 0 ? active.lower_bound({points[index].y - window, -1})
                                : active.begin());
         entry != active.end() && (best < 0 || entry->first <= points[index].y + window);
         ++entry) {
      const long long candidate = squaredDistance(points[index], points[entry->second]);
      if (best < 0 || candidate < best) {
        best = candidate;
        bestFirst = std::min(points[index].index, points[entry->second].index);
        bestSecond = std::max(points[index].index, points[entry->second].index);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort | O(N log N) | O(N) |
| sweep | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
