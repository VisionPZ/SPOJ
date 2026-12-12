# MTOTALF - Total Flow (SPOJ)

<https://www.spoj.com/problems/MTOTALF/>

## Problem

A farm map has N pipes between named nodes, where node names are the letters `A-Z` and `a-z` (upper and lower case are different nodes). Each pipe has a flow capacity. Pipes in series pass the minimum capacity, pipes in parallel add their capacities, and a pipe to nothing contributes nothing. Reduce the whole network to the total flow capacity between the well `A` and the barn `Z`, which is exactly the maximum flow from `A` to `Z`.

| item | bound |
|---|---|
| pipes N | 1 to 700 |
| nodes | 52 (`A-Z`, `a-z`) |
| capacity F | 1 to 1000 |

Sample:

```
5
A B 3
B C 3
C D 5
D Z 4
B Z 6
```

Output:

```
3
```

## Idea

Build a flow network on 52 nodes: `A-Z` map to 0-25 and `a-z` to 26-51, the source is `A` (0) and the sink is `Z` (25). Every pipe is undirected, so it becomes a pair of residual arcs that both start with the pipe capacity. Dinic's algorithm computes the maximum flow: BFS builds a level graph, and DFS pushes a blocking flow along it.

## Why It Works

1. The series/parallel/dangling reduction rules compute the two-terminal capacity of a series-parallel network, which equals its maximum `A`-to-`Z` flow by max-flow min-cut.
2. Modeling each undirected pipe as two arcs of capacity F keeps the net flow through it within `[-F, F]`, the correct undirected constraint.
3. Dinic terminates because every phase strictly increases the BFS distance from source to sink, and each blocking flow saturates at least one level-graph edge.
4. The flow value is an integer sum of capacities, at most `700 * 1000 = 700000`, so `long long` arithmetic is exact.

| term | meaning |
|---|---|
| `adjacency` | residual graph over 52 nodes |
| `level` | BFS distance layer of each node |
| `cursor` | next unexplored arc per node in a phase |

## Code

```cpp
    adjacency[from].push_back({to, static_cast<int>(adjacency[to].size()), capacity});
    adjacency[to].push_back({from, static_cast<int>(adjacency[from].size()) - 1, capacity});
```

```cpp
    const long long pushed = pushFlow(arc.to, sink, std::min(limit, arc.capacity));
```

```cpp
  while (buildLevels(0, 25)) {
    std::fill(cursor.begin(), cursor.end(), 0);
    while (true) {
      const long long pushed = pushFlow(0, 25, 1000000000000000000LL);
      if (pushed == 0) break;
      total += pushed;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one Dinic phase | O(V * E) | O(V + E) |
| whole run | O(V^2 * E) | O(V + E) |

| measure | Big O |
|---|---|
| time | V=52, E up to 1400 residual arcs, far inside the limit |
| space | O(V + E) |
