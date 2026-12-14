# RTREE - Roger and tree (SPOJ)

<https://www.spoj.com/problems/RTREE/>

## Problem

A rooted tree with N vertices (root R) and Q queries, each an integer S. For every query print the longest path (diameter) inside the subtree of S.

| item | bound |
|---|---|
| N | up to 100000 |
| Q | up to 100000 |
| S | 1 to N |

Sample:

```
3
1 2
1 3
1
2
1
2
```

Output:

```
2
0
```

## Idea

Root the tree at R once, then process vertices bottom-up. Each vertex keeps two numbers: `height`, the deepest distance below it, and `diameter`, the longest path inside its subtree. A path either stays inside one child subtree or passes through the vertex, joining its two deepest children.

## Why It Works

1. Every path in the subtree of `v` either lies entirely in one child subtree or passes through `v`.
2. The best through-`v` path joins the two largest child heights, `best + second`, or just `best` when there is one child.
3. Child diameters are already optimal by induction, so taking the maximum over all options gives the exact subtree diameter.
4. Heights and diameters are only combined by addition and comparison, so 32-bit integers suffice (values are below 100000).

| term | meaning |
|---|---|
| `height[v]` | longest downward distance from `v` |
| `diameter[v]` | longest path inside the subtree of `v` |

## Code

```cpp
    for (int u : adj[v]) {
      if (u == parent[v]) continue;
      parent[u] = v;
      stack.push_back(u);
    }
```

```cpp
    int through = best < 0 ? 0 : best;
    if (second >= 0) through = best + second;
    diameter[v] = std::max(bestDiameter, through);
    height[v] = best < 0 ? 0 : best;
```

## Complexity

| phase | time | space |
|---|---|---|
| rooting | O(N) | O(N) |
| bottom-up DP | O(N) | O(N) |
| queries | O(Q) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + Q) |
| space | O(N) |
