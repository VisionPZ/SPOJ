# MOBIVINA - MobiZone vs VinaGone (SPOJ)

<https://www.spoj.com/problems/MOBIVINA/>

## Problem

N people join a shared network of two providers. Person i pays `Mi` to use MobiZone or `Vi` to use VinaGone, and every pair i, j pays `Cij` when the two use different providers. Choose one provider per person so the total payment is minimum.

| item | bound |
|---|---|
| N | up to 250 |
| `Mi`, `Vi`, `Cij` | at most 1000 each |

Sample:

```
3
1 1 10
10 10 1
0 0 1
0 0 1
1 1 0
```

Output:

```
5
```

## Idea

The cost is an s-t minimum cut. Build a graph with a source `s`, a sink `t`, one node per person, an edge `s -> i` of capacity `Mi`, an edge `i -> t` of capacity `Vi`, and an undirected edge `i <-> j` of capacity `Cij` for every pair. A cut `(S, T)` puts each person on one side: a person on the `T` side cuts `s -> i` and pays `Mi`, a person on the `S` side cuts `i -> t` and pays `Vi`, and a pair split across the cut pays `Cij`. The minimum cut is therefore the minimum total cost, and by the max-flow min-cut theorem it equals the maximum flow, computed with Dinic.

## Why It Works

1. Every provider assignment defines a cut: people on MobiZone go with the source, the rest with the sink.
2. The capacity of that cut is exactly the assignment cost, because each person contributes the price of the chosen provider and each split pair contributes `Cij`.
3. Conversely every cut defines an assignment, so the minimum cut ranges over exactly the legal assignments.
4. Max-flow min-cut guarantees that the maximum flow value equals the minimum cut, and Dinic computes the maximum flow with integer capacities without any rounding.

| term | meaning |
|---|---|
| `source` | super source `s`, node N |
| `sink` | super sink `t`, node N+1 |
| `total` | maximum flow = minimum cost |

## Code

```cpp
      adjacency[first].push_back({second, cost, static_cast<int>(adjacency[second].size())});
      adjacency[second].push_back({first, cost, static_cast<int>(adjacency[first].size()) - 1});
```

```cpp
  while (buildLevels(source, sink)) {
    std::fill(next.begin(), next.end(), 0);
    while (true) {
      const int pushed = pushFlow(source, sink, 1000000000);
      if (pushed == 0) break;
      total += pushed;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| Dinic | O(V^2 E) worst case | O(V + E) |

With `V = N + 2 <= 252` and `E = O(N^2)` arcs the graph has at most about 63000 arcs, and the measured worst case of the local suite is 25 ms against the 1 s limit.
