# FASTFLOW - Fast Flow (SPOJ)

<https://www.spoj.com/problems/FASTFLOW/>

## Problem

Given an undirected graph of N vertices (up to 5000) and M weighted edges (up to 30000, with duplicates and self-loops allowed), print the maximum flow from 1 to N, which may exceed 32 bits.

| item | bound |
|---|---|
| vertices N | 2 to 5000 |
| edges M | 1 to 30000 |
| capacity | 1 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4 6
1 2 3
2 3 4
3 1 2
2 2 5
3 4 3
4 3 3
```

Output:

```
5
```

## Idea

Dinic's algorithm: repeatedly build the level graph by breadth-first search, then push blocking flows along shortest augmenting paths with a current-arc pointer. Undirected edges are stored as a pair of residual arcs both starting at capacity C, and self-loops are dropped.

## Why It Works

1. Every augmenting path increases the flow, and no path in the level graph means the flow is maximal (the classic Dinic argument).
2. For an undirected edge, allowing residual capacity in both directions with total C models sending flow either way.
3. The current-arc pointer makes each blocking-flow phase linear in the edges.
4. Capacities and totals use 64 bits, so large flows do not overflow.

| term | meaning |
|---|---|
| `Arc` | target, residual capacity, reverse index |
| `level` | distance from the source in the residual graph |
| `next` | current arc per vertex |

## Code

```cpp
    if (pushed > 0) {
      arc.capacity -= pushed;
      adjacency[arc.to][arc.reverse].capacity += pushed;
      return pushed;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one phase | O(E) | O(V + E) |
| whole flow | O(V^2 E) worst case | O(V + E) |

| measure | Big O |
|---|---|
| time | O(V^2 E) worst case, far faster in practice |
| space | O(V + E) |
