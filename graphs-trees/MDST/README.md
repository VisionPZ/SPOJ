# MDST — Minimum Diameter Spanning Tree (SPOJ)

https://www.spoj.com/problems/MDST

## Problem

Given a connected undirected unweighted graph, build a spanning tree that makes the longest path between any two nodes as short as possible. Output that shortest possible diameter.

**Input** is one or more test cases. The first integer `t` is the number of graphs. Each graph opens with `n`, the number of nodes (`1 < n < 1001`), followed by `n` lines. Line `i` lists a node label, its degree, and the labels of its neighbors in any order. Nodes are numbered 1..n. Every graph has exactly one connected component.

**Output** one integer per test case: the minimum possible diameter of a spanning tree of that graph.

| Metric | Bound |
|---|---|
| Nodes | ≤ 1000 |
| Time limit | 3000 ms |
| Memory limit | 256 MB |

### Sample

```
Input:
1
4
1 2 2 4
2 3 1 3 4
3 2 2 4
4 3 1 2 3

Output:
2
```

## Idea

Pick the shortest center and measure twice the distance to the farthest node. A spanning tree's diameter is the longest distance between two nodes in that tree. The center of a tree is the node (or edge midpoint) that minimizes the maximum distance to any node. Instead of building every tree, we test every candidate center and compute the diameter it forces.

The center can be a node or the middle of an edge. For a node `v` the tree diameter is `2 × max_dist_from_v`. For an edge `(u, v)` the diameter is the shortest split of the remaining nodes between `u` and `v` so the path from a node on one side to a node on the other side is as short as possible.

Root the tree at the edge `(u, v)`. Each node `x` connects to the closer of `u` or `v`. The diameter is the maximum over pairs of nodes: if both pick the same side the path passes through `u` or `v` alone; if they pick opposite sides the path crosses the edge. This is an all-pairs shortest path problem inside a candidate set.

The trick: sort all nodes by `dist[u][x]`. Walk through them and keep only those that also improve `dist[v][x]` — a monotonic stack of both dimensions. The best split is at one of the adjacent pairs in the stack, costing one comparison per adjacent pair instead of testing every partition.

Cost: `O(n³)` for Floyd-Warshall all-pairs distances, then `O(n²)` for the center check.

## Why It Works

**Fact 1 – All-pairs distances.** Floyd-Warshall on an unweighted graph sets each edge to length 1. The distance matrix `dist[u][v]` holds the shortest path length (in edges) between every pair.

**Fact 2 – Two kinds of center.** The center of the MDST is either a single node (with all tree edges radiating from it) or a pair of adjacent nodes that serve as the central edge (everything connects to the closer endpoint). These are the only two cases proved by the tree-center theorem for unweighted graphs.

**Fact 3 – Node center diameter.** If node `v` is the center, the MDST is any tree rooted at `v`. The farthest node `x` has distance `dist[v][x]`. Any other node `y` is at most that same distance, so the longest path, `v → x` and back to `y`, has length `dist[v][x] + dist[v][y] ≤ 2 × dist[v][x]`. The diameter is therefore `2 × max_x dist[v][x]`.

**Fact 4 – Edge center diameter.** Given edge `(u, v)`, assign each node `x` to the closer of `u` and `v`. The farthest pair must be: both on the `u` side (path length `dist[u][a] + dist[u][b]`), both on the `v` side (`dist[v][a] + dist[v][b]`), or one on each side (`dist[u][a] + 1 + dist[v][b]`).

**Fact 5 – Sorting and convex stack.** Sort nodes by `dist[u]`. The stack keeps nodes with strictly increasing `dist[u]` and strictly decreasing `dist[v]`. For any two adjacent nodes `p` and `q` in the stack, the partition that puts `p` on the `u` side and `q` on the `v` side has diameter `dist[u][p] + 1 + dist[v][q]`. The all-one-side cases are `2 × max_u_dist` and `2 × max_v_dist` from the ends of the stack.

**Worked example.** Four nodes in a square (1–2–3–4–1) minus edge (1,3). Edges: 1-2, 1-4, 2-3, 2-4, 3-4. Distances from node 2: to 1=1, to 3=1, to 4=1. Node center 2 gives diameter `2 × 1 = 2`. Edge (2,4): sorted by dist[2] = [node 2:0, node 1:1, node 4:1, node 3:1]. Stack builds to [4, 3]. Max from 2 = 1, max from 4 = 2. Split: `1 + dist[2][4] + dist[4][3] = 1 + 1 + 1 = 3`. Minimum over all candidates: 2.

## Code

The program has three parts: input parsing, all-pairs distances, and diameter search.

```cpp
const int MAX_NODES = 1001;
const int INFINITY = 100000000;

int nodeCount;
int graph[MAX_NODES][MAX_NODES];
int dist[MAX_NODES][MAX_NODES];
```

Flat arrays sized to `1001` fit the bound. `graph` stores adjacency (0/1), `dist` stores shortest path lengths. `INFINITY` is safely larger than any possible path (max edges in a 1000-node path is 999).

```cpp
int convexStack[MAX_NODES];
int sortedNodes[MAX_NODES];
int sortRoot;

bool compareByDist(const int first, const int second) {
  return dist[sortRoot][first] < dist[sortRoot][second];
}
```

`sortedNodes` is a permutation of node labels, sorted by distance from `sortRoot`. `convexStack` builds the decreasing-`dist[v]` stack. The global `sortRoot` lets `std::sort` use a two-argument comparator referencing a configurable root.

```cpp
for (int lineIndex = 1; lineIndex <= nodeCount; ++lineIndex) {
    int vertexLabel;
    int degree;
    scanf("%d%d", &vertexLabel, &degree);
    while (degree--) {
      int neighbor;
      scanf("%d", &neighbor);
      graph[vertexLabel][neighbor] = 1;
      graph[neighbor][vertexLabel] = 1;
      dist[vertexLabel][neighbor] = 1;
      dist[neighbor][vertexLabel] = 1;
    }
  }
```

Each line starts with the node label and its degree, then degree neighbors. Undirected: set both `graph` and `dist` symmetrically. Edge weight is 1 (unweighted).

```cpp
  for (int middleIndex = 1; middleIndex <= nodeCount; ++middleIndex) {
    for (int sourceIndex = 1; sourceIndex <= nodeCount; ++sourceIndex) {
      int sourceMid = dist[sourceIndex][middleIndex];
      for (int targetIndex = 1; targetIndex <= nodeCount; ++targetIndex) {
        int candidate = sourceMid + dist[middleIndex][targetIndex];
        if (candidate < dist[sourceIndex][targetIndex]) {
          dist[sourceIndex][targetIndex] = candidate;
        }
      }
    }
  }
```

Classic Floyd-Warshall three-loop. Kernel: a shorter path through `middleIndex` replaces the stored value. After this, `dist[u][v]` is the shortest edge count.

```cpp
  for (int firstNode = 1; firstNode < nodeCount; ++firstNode) {
    sortRoot = firstNode;
    sort(sortedNodes, sortedNodes + nodeCount, compareByDist);
```

Sort all nodes by distance from `firstNode` before testing its incident edges. Each outer iteration reuses the sorted order.

```cpp
    for (int secondNode = firstNode + 1; secondNode <= nodeCount; ++secondNode) {
      if (!graph[firstNode][secondNode]) {
        continue;
      }
      int stackSize = 0;
      for (int nodePos = 0; nodePos < nodeCount; ++nodePos) {
        int currentNode = sortedNodes[nodePos];
        while (stackSize > 0 &&
               dist[secondNode][convexStack[stackSize - 1]] <=
               dist[secondNode][currentNode]) {
          --stackSize;
        }
        if (stackSize > 0 &&
            dist[firstNode][convexStack[stackSize - 1]] ==
                dist[firstNode][currentNode] &&
            dist[secondNode][convexStack[stackSize - 1]] >=
                dist[secondNode][currentNode]) {
          continue;
        }
        convexStack[stackSize] = currentNode;
        ++stackSize;
      }
```

For each edge `(firstNode, secondNode)`, build the monotonic stack from the sorted list. The while-loop pops nodes that are no better on the `secondNode` side. The if-check skips nodes that are exactly equal on `firstNode` and no better or worse on `secondNode`, keeping the stack strictly improving.

```cpp
      int allOnV = 2 * dist[secondNode][convexStack[0]];
      if (allOnV < bestDiameter) {
        bestDiameter = allOnV;
      }
      int allOnU = 2 * dist[firstNode][convexStack[stackSize - 1]];
      if (allOnU < bestDiameter) {
        bestDiameter = allOnU;
      }
      for (int splitPos = 1; splitPos < stackSize; ++splitPos) {
        int candidateDiameter =
            1 + dist[firstNode][convexStack[splitPos - 1]] +
            dist[secondNode][convexStack[splitPos]];
        if (candidateDiameter < bestDiameter) {
          bestDiameter = candidateDiameter;
        }
      }
    }
  }
```

Three diameter formulas: all nodes on `secondNode` side (`2 × max_dist_v`), all on `firstNode` side (`2 × max_dist_u`), or split at the adjacent pair in the stack (`dist[u][p] + 1 + dist[v][q]`). The `candidateDiameter` is an integer because edge weight is 1.

```cpp
int main() {
  int testCases;
  scanf("%d", &testCases);
  while (testCases--) {
    solveCase();
  }
  return 0;
}
```

Read `t`, loop `t` times. No multi-case bookkeeping needed.

## Complexity

| Phase | Time | Space | Notes |
|---|---|---|---|
| Input | `O(n²)` | `O(n²)` | Two `1001×1001` matrices |
| Floyd-Warshall | `O(n³)` | `O(1)` | 3 nested loops, each to `n` |
| Diameter search | `O(n²)` | `O(n)` | One sort per node, `O(log n)` each |

Total: `O(n³)` time, `O(n²)` memory. For `n ≤ 1000`, the cubic loop runs about 1 billion iterations, which clears a 3-second C++ bound with `-O2`. A per-edge BFS (`O(n × (n + m))`) would also work but the matrix form is simpler and fits the limit.