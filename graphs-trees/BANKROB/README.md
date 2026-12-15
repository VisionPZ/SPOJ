# BANKROB - Bank robbers (SPOJ)

<https://www.spoj.com/problems/BANKROB/>

## Problem

An undirected city map has n crossroads and m streets, plus two crossroads s and t. Blocking a crossroad removes it. Output the minimum number of crossroads whose blocking disconnects s from t (s and t themselves stay open, and no street connects them directly).

| item | bound |
|---|---|
| n | 1 < n <= 1000 |
| m | 1 <= m <= 5000 |
| streets | simple graph, no direct s-t street |

Sample: the statement graph with s=1, t=10 gives `2`, and with s=5, t=10 gives `3`.

## Idea

This is a minimum vertex cut, which equals the maximum number of internally vertex-disjoint s-t paths (Menger). Split every vertex v into `v_in -> v_out`: capacity 1 for ordinary crossroads, infinity for s and t. Every street {a,b} becomes `a_out -> b_in` and `b_out -> a_in` with infinite capacity. Then the answer is the max flow from `s_out` to `t_in`.

## Why It Works

1. Any unit of flow from `s_out` to `t_in` must cross at least one finite `v_in -> v_out` edge, so the flow value is bounded by the number of internally disjoint paths.
2. Conversely each vertex-disjoint path family is a feasible flow, so max flow = max disjoint paths = min vertex cut.
3. A cut of the split network can be mapped to blocked crossroads (the saturated finite split edges), and blocked crossroads give a cut of the same size.
4. Infinite capacities on s and t mean the endpoints can never be part of the cut, and infinite street edges mean only crossroads, never streets, are counted.

| term | meaning |
|---|---|
| `crossroads` | n |
| `streets` | m |
| `kInfinity` | capacity large enough to never be cut |

## Code

```cpp
  for (int vertex = 1; vertex <= crossroads; vertex++) {
    if (vertex == source || vertex == target) {
      flow.addEdge(inNode(vertex), outNode(vertex), kInfinity);
    } else {
      flow.addEdge(inNode(vertex), outNode(vertex), 1);
    }
  }
```

```cpp
      if (edge.capacity > 0 && level[edge.to] == level[node] + 1) {
        int sent = push(edge.to, sink, std::min(flow, edge.capacity));
        if (sent > 0) {
          edge.capacity -= sent;
          adjacency[edge.to][edge.reverse].capacity += sent;
          return sent;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| build split graph | O(n + m) | O(n + m) |
| Dinic max flow | O(V^2 E) worst case, V = 2n, E = n + 2m | O(V + E) |

| measure | Big O |
|---|---|
| time | O(n^2 (n + m)) worst case |
| space | O(n + m) |
