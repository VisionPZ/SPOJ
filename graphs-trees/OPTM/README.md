# OPTM — Optimal Marks (SPOJ)
<https://www.spoj.com/problems/OPTM/>

## Problem

An undirected graph has one integer mark per node between 0 and 2^31 - 1. An edge between nodes u and v costs `mark[u] xor mark[v]`. The total cost is the sum over all edges. Some nodes already have known marks; the rest must be chosen to minimize the total cost.

Input: T test cases. Each case gives N nodes and M edges, then the edge list, then K known node-mark pairs. Output: one integer per node, the assigned mark for each node from 1 to N. When multiple solutions have the same total cost, choose the one with the smallest sum of marks; any of those is acceptable.

| Item | Bound |
| --- | --- |
| Test cases T | at most 10 |
| Nodes N | at most 500 |
| Edges M | at most 3000 |
| Mark range | 0 to 2^31 - 1 |
| Time limit | 6 s |
| Memory limit | 1536 MB |

The sample has one test case with three nodes:

```
1
3 2
1 2
2 3
2
1 5
3 100
```

```
5
4
100
```

Node 1 has mark 5 (binary 101), node 3 has mark 100 (binary 1100100). The assigned mark for node 2 is 4, giving edge costs 5 xor 4 = 1 and 4 xor 100 = 96, total 97.

## Idea

Split every mark into its 31 independent bits, because XOR works bit by bit. Solving one bit at a time reduces the problem to assigning 0 or 1 to each node, with some fixed, to minimize the number of edges whose endpoints differ — a classic minimum cut on a graph.

The program builds one flow network per bit. Each undirected edge becomes two arcs of capacity 1. A known node with bit=1 connects to the source with infinite capacity; a known node with bit=0 connects to the sink. The minimum s-t cut of this network separates the nodes into two sets: the source side gets bit=1, the sink side gets bit=0. Running Dinic (a fast maximum-flow algorithm) on 31 such networks assigns every bit of every node.

A single maximum flow costs O(E √V) in the worst case (m ≤ 3000, n ≤ 500), so 31 flows per test case stay well under the limit. The naive approach of trying all 2^(free nodes) mark assignments is impossible.

Takeaway: bit independence plus minimum cut replaces an exponential search with 31 flow computations.

## Why It Works

1. XOR is bit-independent: `a xor b` = sum over bits of `(a_bit xor b_bit) * 2^bit`. Minimizing total XOR cost equals minimizing the cost per bit independently.
2. For a single bit, each node is either 0 or 1. An edge contributes 1 to the cost only when its endpoints differ — exactly the capacity of an edge cut on the graph.
3. A minimum s-t cut with capacity-1 edges finds the smallest set of edges whose removal separates the forced-1 nodes from the forced-0 nodes. The source-side nodes get 1, sink-side nodes get 0.
4. Infinite-capacity arcs from the source to known-1 nodes and from known-0 nodes to the sink force them to stay on their assigned side. Any finite cut must keep them correct, or it would cut an infinite arc.

| Term | Meaning |
| --- | --- |
| `source` (node 0) | represents bit value 1 |
| `sink` (node N+1) | represents bit value 0 |
| `infinite` (2^29) | large enough to never be part of a minimum cut |
| `findReachable` | DFS from source after max flow marks nodes that get bit=1 |

A script traces the first sample case through all 31 bits. Only the relevant bits are shown:

```
| bit | forced 1 | forced 0 | source-side after cut | node 2 gets |
| --- | --- | --- | --- | --- |
| 0 | node 1 | node 3 | {1} | 0 |
| 1 | none | node 1, node 3 | {} | 0 |
| 2 | node 1 | node 3 | {1} | 0 |
| 3-5 | none | none | all sink | 0 |
| 6 | node 3 | node 1 | {2, 3} | 1 |
| 7-30 | none | node 1, node 3 | {} | 0 |

node 2 = 0b00000100 = 4
```

The result matches the expected output.

## Code

**Graph storage.** Flat arrays hold edges and Dinic state.

```cpp
#include <cstdio>
#include <cstring>
#include <queue>
#include <algorithm>

const int maxNodes = 502;
const int maxEdges = 30010;
const int infinite = 1 << 29;

int nodeCount;
int edgeCount;
int totalArcs;
int firstArc[maxNodes];
int toNode[maxEdges];
int nextArc[maxEdges];
int arcCapacity[maxEdges];
int nodeLevel[maxNodes];
int currentArc[maxNodes];
int edgeFirst[3010];
int edgeSecond[3010];
int knownNode[510];
int knownMark[510];
int finalMark[maxNodes];
```

All arrays are sized to the maximum per the problem statement. No dynamic allocation happens at runtime.

**Edge construction.** Each undirected edge becomes two directed arcs. Each arc is stored in an adjacency list by index.

```cpp
void addArc(int source, int target, int capacity) {
  toNode[totalArcs] = target;
  arcCapacity[totalArcs] = capacity;
  nextArc[totalArcs] = firstArc[source];
  firstArc[source] = totalArcs;
  totalArcs += 1;
}

void addUndirectedEdge(int u, int v, int capacity) {
  addArc(u, v, capacity);
  addArc(v, u, capacity);
}
```

Arcs are stored in pairs so that the residual of arc i is arc i xor 1. Each call adds one directed arc; `addUndirectedEdge` adds two, creating one pair per direction.

**BFS layer graph.** Builds the level graph for Dinic.

```cpp
int breadthFirstSearch(int source, int sink) {
  std::queue<int> bfsQueue;
  memset(nodeLevel, -1, sizeof(nodeLevel));
  nodeLevel[source] = 0;
  bfsQueue.push(source);
  while (!bfsQueue.empty()) {
    int current = bfsQueue.front();
    bfsQueue.pop();
    for (int arcIndex = firstArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
      int next = toNode[arcIndex];
      if (arcCapacity[arcIndex] > 0 && nodeLevel[next] == -1) {
        nodeLevel[next] = nodeLevel[current] + 1;
        bfsQueue.push(next);
      }
    }
  }
  return nodeLevel[sink] != -1;
}
```

Returns true when the sink is reachable. `nodeLevel` is -1 for unreachable nodes.

**DFS blocking flow.** Sends flow along the level graph.

```cpp
int depthFirstSearch(int current, int sink, int incomingFlow) {
  if (current == sink) return incomingFlow;
  for (int &arcIndex = currentArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
    int next = toNode[arcIndex];
    if (arcCapacity[arcIndex] > 0 && nodeLevel[next] == nodeLevel[current] + 1) {
      int pushed = depthFirstSearch(next, sink, std::min(incomingFlow, arcCapacity[arcIndex]));
      if (pushed > 0) {
        arcCapacity[arcIndex] -= pushed;
        arcCapacity[arcIndex ^ 1] += pushed;
        return pushed;
      }
    }
  }
  return 0;
}
```

Uses `currentArc` to skip already-saturated arcs per node (current arc optimization). Pairs at even/odd indices let `arcIndex ^ 1` reach the reverse arc.

**Dinic main loop.** Runs BFS and DFS until no augmenting path exists.

```cpp
int dinicMaximumFlow(int source, int sink) {
  int totalFlow = 0;
  while (breadthFirstSearch(source, sink)) {
    memcpy(currentArc, firstArc, sizeof(currentArc));
    while (true) {
      int pushed = depthFirstSearch(source, sink, infinite);
      if (pushed == 0) break;
      totalFlow += pushed;
    }
  }
  return totalFlow;
}
```

Each BFS builds the level graph; the DFS inner loop exhausts all blocking flows.

**Reachability marking.** After max flow, nodes reachable from the source in the residual graph have bit=1.

```cpp
void findReachable(int current, int bitValue) {
  if (finalMark[current] & (1 << bitValue)) return;
  finalMark[current] |= (1 << bitValue);
  for (int arcIndex = firstArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
    if (arcCapacity[arcIndex] > 0) {
      findReachable(toNode[arcIndex], bitValue);
    }
  }
}
```

Traverses only arcs with remaining capacity. Sets the corresponding bit in `finalMark` for every visited node.

**Input scanner.** Reads integers from stdin, one character at a time.

```cpp
int readInt() {
  int result = 0;
  int character = getchar();
  while (character < '0' || character > '9') character = getchar();
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = getchar();
  }
  return result;
}
```

Skips non-digit characters, then builds the integer. No format string parsing overhead.

**Driver.** Processes all test cases and all 31 bits.

```cpp
int main() {
  int testCount = readInt();
  while (testCount--) {
    nodeCount = readInt();
    edgeCount = readInt();
    for (int i = 0; i < edgeCount; ++i) {
      edgeFirst[i] = readInt();
      edgeSecond[i] = readInt();
    }
    int knownCount = readInt();
    for (int i = 0; i < knownCount; ++i) {
      knownNode[i] = readInt();
      knownMark[i] = readInt();
    }
    memset(finalMark, 0, sizeof(finalMark));
    int source = 0;
    int sink = nodeCount + 1;
    for (int bit = 0; bit < 31; ++bit) {
      memset(firstArc, -1, sizeof(firstArc));
      totalArcs = 0;
      for (int i = 0; i < edgeCount; ++i) {
        addUndirectedEdge(edgeFirst[i], edgeSecond[i], 1);
      }
      for (int i = 0; i < knownCount; ++i) {
        int nodeIndex = knownNode[i];
        if (knownMark[i] & (1 << bit)) {
          addArc(source, nodeIndex, infinite);
          addArc(nodeIndex, source, 0);
        } else {
          addArc(nodeIndex, sink, infinite);
          addArc(sink, nodeIndex, 0);
        }
      }
      dinicMaximumFlow(source, sink);
      findReachable(source, bit);
    }
    for (int i = 1; i <= nodeCount; ++i) {
      printf("%d\n", finalMark[i]);
    }
  }
  return 0;
}
```

The outer loop builds 31 networks, one per bit. Each network is reset by clearing `firstArc`. The flow determines which nodes sit on the source side; those nodes get the current bit set in their mark.

## Complexity

Each bit runs one Dinic maximum flow on the same graph with n+2 nodes and up to 2m+2k arcs.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | O(total tokens) | O(total input) |
| One Dinic flow | O(E √V) worst case | O(V + E) |
| Per-bit network build | O(E + K) | O(E) |
| All 31 bits | O(31 × E √V) | O(V + E) |
| Output | O(N × cases) | O(block size) |

| Measure | Big O |
| --- | --- |
| Time per test case | O(31 × M √N) |
| Space | O(N + M) |

A brute force over all free-mark assignments would cost O(2^N × M) per test case. The bit-min-cut approach reduces this to 31 maximum-flow computations.