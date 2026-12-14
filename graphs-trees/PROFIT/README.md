# PROFIT - Maximum Profit (SPOJ)

<https://www.spoj.com/problems/PROFIT/>

## Problem

A cellphone company can build service stations among `n` candidate sites. Site `i` costs `P_i`. There are `m` user groups; group `i` communicates through stations `A_i` and `B_i` and pays `C_i` when both stations exist. Choose the stations to build so that collected profit minus building cost is maximal.

**Input** - `T` tests. Each test: `n m`, then the `n` costs, then `m` lines `A_i B_i C_i`.

**Output** - One line per test: the maximum profit. Building nothing is allowed, so the answer is never negative.

| item | bound |
|---|---|
| tests T | unbounded in the statement |
| stations n | 1 ... 5000 |
| groups m | 0 ... 50000 |
| cost P_i | 0 ... 100 |
| profit C_i | 0 ... 100 |
| time limit | 2 s |
| memory limit | 1536 MB |

Sample:

```
1
5 5
1 2 3 4 5
1 2 3
2 3 4
1 3 3
1 4 2
4 5 3
```

Output:

```
4
```

## Idea

This is a maximum-weight closure problem. A solution picks a set of groups and a set of stations, and a group may be picked only when both of its stations are picked. Build a flow network with a source and a sink:

- source to group node, capacity `C_i`;
- group node to each of its two station nodes, capacity infinity;
- station node to sink, capacity `P_i`.

Let `S` be the sum of all `C_i`. Any finite cut has capacity `S - profit(closure)` for the closure on the source side, so the best profit is `S - maxflow`. Dinic computes the max flow; the graph has `n + m + 2` nodes and `n + 3m` forward edges.

## Why It Works

1. If a group is on the source side of a cut, both its stations must be too, otherwise an infinite edge crosses the cut; so the source side is exactly a closed set (groups imply their stations).
2. The cut pays `C_i` for every group left outside and `P_j` for every station kept inside, which is `S` minus the closure profit.
3. Minimizing the cut therefore maximizes the profit, and the empty closure (all groups outside, no stations inside) gives profit 0, matching the possibility of building nothing.
4. In the sample, `S = 15`; building stations 1, 2, 3 costs 6 and satisfies groups worth 10, for profit 4, and the min cut is 11.

| term | meaning |
|---|---|
| `S` | sum of all group profits |
| closure | station set with every chosen group's endpoints inside |

## Code

```cpp
  void addEdge(int from, int to, int capacity) {
    edges.push_back({to, head[from], capacity});
    head[from] = static_cast<int>(edges.size()) - 1;
    edges.push_back({from, head[to], 0});
    head[to] = static_cast<int>(edges.size()) - 1;
  }
```

Forward edge plus zero-capacity reverse edge, stored in one flat array; the reverse of edge `e` is `e ^ 1`.

```cpp
  int maxFlow(int source, int sink) {
    int total = 0;
    while (bfs(source, sink)) {
      current = head;
      int pushed;
      while ((pushed = dfs(source, sink, infiniteCapacity)) > 0) {
        total += pushed;
      }
    }
    return total;
  }
```

Dinic: BFS layers the residual graph, then blocking flows are pushed with a current-edge pointer per node.

```cpp
      int groupNode = stationCount + group;
      flow.addEdge(source, groupNode, profit);
      flow.addEdge(groupNode, first - 1, infiniteCapacity);
      flow.addEdge(groupNode, second - 1, infiniteCapacity);
```

Network construction for one group: its profit enters from the source and its two stations are reachable through infinite-capacity edges.

```cpp
    printf("%lld\n", totalProfit - flow.maxFlow(source, sink));
```

The answer is the total group profit minus the min cut.

## Complexity

| phase | time | space |
|---|---|---|
| build network per test | O(n + m) | O(n + m) |
| Dinic | O(V^2 E) worst case, far less on these networks | O(V + E) |
| output | O(1) per test | O(1) |

With `V = n + m + 2` and `E = n + 3m`, the largest legal test has 55002 nodes and 310000 residual edges; the measured suite runs it well inside the 2 s limit.
