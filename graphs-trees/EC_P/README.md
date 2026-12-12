# EC_P - Critical Edges (SPOJ)

<https://www.spoj.com/problems/EC_P/>

## Problem

For each connected graph, list its critical edges (bridges): edges whose removal disconnects the graph. Print `Caso #n`, then the count and the edges as `x y` with `x < y`, sorted by `x` then `y`. If none exist, print `Sin bloqueos`.

Input: `NC` cases, each with `N M`, then `M` edges.

| item | bound |
|---|---|
| cases | 1 to 200 |
| nodes `N` | 1 to 700 |
| edges `M` | N-1 to N(N-1)/2 |
| time limit | 0.1 s |
| memory limit | 1536 MB |

Sample (first case):

```
1
5 4
1 2
4 2
2 3
4 5
```

Output:

```
Caso #1
4
1 2
2 3
2 4
4 5
```

## Idea

Run one depth-first search and remember the earliest node each subtree can reach. An edge is critical exactly when the subtree below it cannot reach anything discovered before its parent.

That is Tarjan's bridge algorithm, O(N + M) per case. Deleting each edge and rechecking connectivity would be O(M(N+M)).

## Why It Works

1. In a DFS tree, every non-tree edge connects a node to an ancestor or a descendant.
2. `low[v]` is the smallest discovery time reachable from `v`'s subtree using tree edges and one back edge.
3. A tree edge `(u, v)` is a bridge exactly when `low[v] > discovery[u]`: nothing below `v` reaches `u` or above.
4. Parallel edges are handled by skipping only the parent edge id, not the parent node.
5. Every bridge is a tree edge, so the search finds all of them.

| term | meaning |
|---|---|
| `discovery[node]` | DFS entry time |
| `low[node]` | earliest reachable entry time |
| `edgeOrigin[edge]` | original input id of an adjacency entry |
| `isBridge[id]` | marked when `low[child] > discovery[parent]` |

Example: in a path `1-2-3`, every edge is a bridge; in a triangle, none is.

## Code

The bridge test inside the DFS:

```cpp
      findBridges(next, edgeOrigin[edge]);
      if (low[next] < low[node]) low[node] = low[next];
      if (low[next] > discovery[node]) isBridge[edgeOrigin[edge]] = true;
```

Normalizing and sorting the reported pairs:

```cpp
    std::sort(pairs, pairs + pairCount, [](const Pair& left, const Pair& right) {
      return left.first != right.first ? left.first < right.first : left.second < right.second;
    });
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + M) | O(N + M) |
| all cases | O(sum N + sum M) | O(max N + max M) |

Big O: time O(N + M) per case, space O(N + M).
