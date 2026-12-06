# ASSIGN4 — Another Assignment Problem (SPOJ)

https://www.spoj.com/problems/ASSIGN4

## Problem

There are m worker types, each with a count a(i), and n task types, each with a count b(j). Assign every worker to a task so that all positions are filled and every unit of work is matched to one position. The cost of assigning one worker of type i to one task of type j is C(i, j). Find the minimum total cost.

### Input

First line: number of test cases T (1 ≤ T ≤ 10). Each test case:
- m n
- a(1) … a(m)
- b(1) … b(n)
- m lines of n integers: C(i, j)

### Constraints

| Value | Bound |
|---|---|
| m, n | 1 … 200 |
| a(i), b(i) | 1 … 30000 |
| C(i, j) | 1 … 10000 |
| sum a(i) = sum b(j) | ≤ 6 000 000 |
| Time | 5 s |
| Memory | 1536 MB |

### Sample

```
Input:
2
3 4
3 6 7
2 5 1 8
1 2 3 4
8 7 6 5
9 12 10 11
4 4
1 3 5 7
2 4 2 8
1 4 7 3
4 7 5 3
5 7 8 3
5 3 6 8

Output:
110
54
```

## Idea

Think of each unit of work as a person carrying a token labeled with their worker type, and each position as a bin labeled with a task type. The cost to drop a token into a bin depends on the two labels. We route people to bins through a network: every person of type i goes to a hub for that type, then to any bin of type j at cost C(i, j), then into the bin.

The problem is a transportation problem, a special case of min-cost max-flow on a bipartite graph. We use the successive shortest augmenting path algorithm: find the cheapest route from an unfilled worker type to an unfilled task type, push as many units as the bottleneck allows (the smaller of the remaining supply and remaining demand), update the route costs via potentials, and repeat. Each iteration saturates at least one type, so at most m + n iterations are needed. Potentials keep edge costs non-negative so Dijkstra replaces Bellman–Ford after the first pass.

## Why It Works

1. A min-cost flow on a bipartite graph where supply moves from source to worker types to task types to sink solves the transportation problem exactly.
2. Successive shortest augmenting path finds the globally optimal flow: each augmentation picks the cheapest marginal path in the residual graph under reduced costs, and potentials maintain that reduced costs stay non-negative (Johnson's algorithm).
3. Every augmentation saturates either the source-to-worker edge of the chosen worker type or the task-to-sink edge of the chosen task type, bounding the iteration count by m + n per test case.
4. The initial potentials are zero. After a forward augmentation S → i → j → T, the reverse edge j → i gets reduced cost 0, so later paths can re-route flow if a cheaper assignment appears.

### Worked example

First test case:
| Worker type | Supply | Cost to task 1 | Cost to task 2 | Cost to task 3 | Cost to task 4 |
|---|---|---|---|---|---|
| 1 | 3 | 1 | 2 | 3 | 4 |
| 2 | 6 | 8 | 7 | 6 | 5 |
| 3 | 7 | 9 | 12 | 10 | 11 |

Task demand: 2, 5, 1, 8 (total 16).

After the algorithm runs, the optimal flow is:

| Worker | Task 1 | Task 2 | Task 3 | Task 4 |
|---|---|---|---|---|
| 1 | 0 | 5 | 0 | 0 |
| 2 | 0 | 0 | 0 | 6 |
| 3 | 2 | 0 | 1 | 2 |

Cost = 0×1 + 5×2 + 0×3 + 0×4 + 0×8 + 0×7 + 0×6 + 6×5 + 2×9 + 0×12 + 1×10 + 2×11 = 110.

The algorithm first sends flow from worker 1 (cheapest) to task 1 (its cheapest task), but later re-routes through worker 3 when the reverse edge from task 1 back to worker 1 offers a cheaper global solution.

## Code

```cpp
#include <cstdio>
#include <vector>
#include <queue>
#include <climits>
#include <cstring>
#include <algorithm>
```

Standard headers: `cstdio` for fast `fread` and `fwrite`, `vector` for the adjacency list, `queue` for Dijkstra's priority queue, `climits` for `LLONG_MAX`.

```cpp
int main() {
  static char buf[1 << 20];
  size_t len = fread(buf, 1, sizeof buf, stdin);
  int pos = 0;
  auto nextInt = [&]() {
    while (pos < (int)len && buf[pos] <= 32) pos++;
    int v = 0;
    while (pos < (int)len && buf[pos] > 32) {
      v = v * 10 + (buf[pos] - 48);
      pos++;
    }
    return v;
  };
```

Read the entire input into one buffer and scan integers with a hand-written digit parser. Skips whitespace (bytes ≤ 32). No per-number syscall overhead.

```cpp
  static char obuf[1 << 20];
  int opos = 0;
  auto flush = [&]() { fwrite(obuf, 1, opos, stdout); opos = 0; };
  auto putLong = [&](long long v) {
    static char d[22];
    int p = 21;
    d[21] = 0;
    if (v == 0) { d[--p] = '0'; }
    else { while (v) { d[--p] = (v % 10) + 48; v /= 10; } }
    int l = 21 - p;
    if (opos + l > (int)sizeof obuf - 1) flush();
    memcpy(obuf + opos, d + p, l);
    opos += l;
  };
```

Block-buffered output: format digits into a small local array, then copy into a 1 MiB output buffer. Flush when the buffer is nearly full. Never write per number.

```cpp
  int testCases = nextInt();
  while (testCases--) {
    int workerCount = nextInt();
    int taskCount = nextInt();
    int sourceNode = 0;
    int sinkNode = workerCount + taskCount + 1;
    int nodeCount = sinkNode + 1;
```

Node numbering: 0 = source, 1 … workerCount = worker types, workerCount+1 … workerCount+taskCount = task types, last = sink.

```cpp
    struct Edge {
      int dest;
      long long cost;
      int revEdgeIndex;
      long long capacity;
    };
    std::vector<std::vector<Edge>> graph(nodeCount);
    auto addEdge = [&](int from, int to, long long cap, long long cost) {
      graph[from].push_back({to, cost, (int)graph[to].size(), cap});
      graph[to].push_back({from, -cost, (int)graph[from].size() - 1, 0});
    };

    for (int i = 0; i < workerCount; i++) {
      addEdge(sourceNode, 1 + i, workerSupply[i], 0);
    }
    for (int i = 0; i < workerCount; i++) {
      for (int j = 0; j < taskCount; j++) {
        addEdge(1 + i, 1 + workerCount + j, LLONG_MAX / 4, unitCost[i][j]);
      }
    }
    for (int j = 0; j < taskCount; j++) {
      addEdge(1 + workerCount + j, sinkNode, taskDemand[j], 0);
    }
```

Build the bipartite flow graph: source → worker types (capacity = supply), worker types → task types (infinite capacity, cost = C(i, j)), task types → sink (capacity = demand). Each edge stores a pointer to its reverse edge so residual capacities update in O(1).

```cpp
    std::vector<long long> pot(nodeCount, 0);
    long long flowSent = 0;

    while (flowSent < totalFlow) {
      using Pair = std::pair<long long, int>;
      std::priority_queue<Pair, std::vector<Pair>, std::greater<Pair>> pq;
      std::vector<long long> dist(nodeCount, LLONG_MAX / 4);
      std::vector<int> parentNode(nodeCount, -1);
      std::vector<int> parentEdge(nodeCount, -1);
      dist[sourceNode] = 0;
      pq.push({0, sourceNode});
```

Main loop: run Dijkstra on the residual graph using reduced costs (cost + pot[u] − pot[v]) to find the shortest augmenting path from source to sink.

```cpp
      while (!pq.empty()) {
        auto top = pq.top(); pq.pop();
        int u = top.second;
        if (top.first != dist[u]) continue;
        for (size_t ei = 0; ei < graph[u].size(); ei++) {
          auto& e = graph[u][ei];
          if (e.capacity <= 0) continue;
          long long nd = dist[u] + e.cost + pot[u] - pot[e.dest];
          if (nd < dist[e.dest]) {
            dist[e.dest] = nd;
            parentNode[e.dest] = u;
            parentEdge[e.dest] = (int)ei;
            pq.push({nd, e.dest});
          }
        }
      }
```

Relax every outgoing edge of u that has positive residual capacity. `e.cost + pot[u] − pot[e.dest]` is the reduced cost; it stays non-negative because potentials are maintained by Johnson's rule.

```cpp
      if (dist[sinkNode] == LLONG_MAX / 4) break;

      for (int v = 0; v < nodeCount; v++) {
        if (dist[v] < LLONG_MAX / 4) {
          pot[v] += dist[v];
        }
      }
```

If the sink is unreachable, the graph is exhausted. Update potentials: pot[v] += dist[v] for every reached node. This keeps reduced costs non-negative for the next iteration.

```cpp
      long long bottleneck = LLONG_MAX / 4;
      int cur = sinkNode;
      while (cur != sourceNode) {
        int from = parentNode[cur];
        int ei = parentEdge[cur];
        bottleneck = std::min(bottleneck, graph[from][ei].capacity);
        cur = from;
      }

      cur = sinkNode;
      while (cur != sourceNode) {
        int from = parentNode[cur];
        int ei = parentEdge[cur];
        graph[from][ei].capacity -= bottleneck;
        int revEi = graph[from][ei].revEdgeIndex;
        graph[cur][revEi].capacity += bottleneck;
        cur = from;
      }

      flowSent += bottleneck;
```

Find the bottleneck capacity along the shortest path, then push that much flow and update residual capacities (decrease forward, increase reverse).

```cpp
    long long totalCost = 0;
    for (int u = 0; u < nodeCount; u++) {
      for (auto& e : graph[u]) {
        int revEi = e.revEdgeIndex;
        long long flow = graph[e.dest][revEi].capacity;
        if (flow > 0 && e.cost > 0) {
          totalCost += flow * e.cost;
        }
      }
    }
```

Sum the cost over every worker-to-task edge that has flow. The flow amount is stored in the reverse edge's capacity.

```cpp
    putLong(totalCost);
    obuf[opos++] = '\n';
    if (opos > (int)sizeof obuf - 100) flush();
  }
  flush();
  return 0;
}
```

Output the cost for each test case, flush the buffer at the end.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Build graph | O(m n) | O(m n) |
| Each SSP iteration | O(E log V) = O(m n log(m + n)) | O(V + E) = O(m n) |
| Iterations | O(m + n) | — |
| **Total** | O((m + n) m n log(m + n)) | O(m n) |

The naive alternative (repeat Bellman–Ford per augmentation) would cost O((m + n)² m n) because each shortest-path pass would scan all edges V times. Dijkstra with potentials brings the log factor inside the per-iteration cost and keeps reduced costs non-negative after the first run.