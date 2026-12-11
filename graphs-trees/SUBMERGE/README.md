# SUBMERGE — Submerging Islands (SPOJ)

<https://www.spoj.com/problems/SUBMERGE/>

## Problem

A connected undirected graph of N islands and M bridges (N up to 10^4, M up to 10^5) is given for several cases ending at `0 0`. Print how many islands, when submerged (removed with their bridges), disconnect part of the city, i.e. the number of articulation points.

| item | bound |
|---|---|
| islands N | 1 to 10000 |
| bridges M | 1 to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3 3
1 2
2 3
1 3
6 8
1 3
6 1
6 3
4 1
6 4
5 2
3 2
3 5
0 0
```

Output:

```
0
1
```

## Idea

Tarjan's depth-first search: record discovery times and low values (the earliest reachable ancestor). A vertex is an articulation point when a child subtree cannot reach above it (`low[child] >= discovery[vertex]`), or when it is the root with more than one child. Edges are tracked by identifier so parallel bridges are handled.

## Why It Works

1. Removing a vertex disconnects the graph exactly when some DFS subtree hangs below it with no back edge above.
2. `low` is the minimum discovery reachable through the subtree, so the condition is exact.
3. The root is special: with one child, removing it leaves the child subtree connected.
4. Edge identifiers avoid treating a parallel bridge as the parent edge.

| term | meaning |
|---|---|
| `discovery` | DFS entry time |
| `low` | earliest reachable discovery |
| `articulation` | flagged removable-disconnecting vertices |

## Code

```cpp
    search(edge.to, edge.id);
    low[node] = std::min(low[node], low[edge.to]);
    if (parentEdge != -1 && low[edge.to] >= discovery[node]) articulation[node] = 1;
    children++;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + M) | O(N + M) |

| measure | Big O |
|---|---|
| time | O(N + M) per case |
| space | O(N + M) |
