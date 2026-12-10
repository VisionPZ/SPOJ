# STEAD — Steady Cow Assignment (SPOJ)

<https://www.spoj.com/problems/STEAD>

## Problem

Each of N cows ranks all B barns from most liked (rank 1) to least liked (rank B). Every barn has a capacity. Assign every cow to a barn so that the spread of ranks the cows receive is as narrow as possible: minimize (highest assigned rank − lowest assigned rank + 1).

**Input** — First line: N and B. Next N lines: each line contains a permutation of 1..B (cow i's preference list, most preferred first). Final line: B integers, the capacity of each barn. The sum of capacities is at least N.

**Output** — One integer: the minimum possible range size.

| Variable | Bound |
|----------|-------|
| N (cows) | 1 … 1000 |
| B (barns) | 1 … 20 |
| Time limit | 1000 ms |
| Memory limit | 65536 KB |

**Sample input**

```
6 4
1 2 3 4
2 3 1 4
4 2 3 1
3 1 2 4
1 3 4 2
1 4 2 3
2 1 3 2
```

**Sample output**

```
2
```

Barn 1 gets cows 1 and 5, barn 2 gets cow 2, barn 3 gets cow 4, barn 4 gets cows 3 and 6. Every cow is assigned to her first or second choice, so the range is 2.

## Idea

Test every possible spread of ranks one at a time, from smallest to largest, and stop at the first spread that lets all cows fit. Since B is at most 20, even a full search over all spreads and all starting positions is fast.

For a given spread k, slide a window of k consecutive ranks across the B choices. For each window, build a flow network: a source, a node per cow, a node per barn, and a sink. Connect a cow to a barn only when the barn sits in the current window of that cow's preference list. Run max flow. If the total flow equals N, every cow can get a barn within that window, and k is feasible.

The answer is the smallest k that passes at least one window.

## Why It Works

1. **Range monotonicity** — If every cow fits inside a window of size k, they also fit inside any larger window. Shrink the window until it breaks, and the last good size is the answer.

2. **Flow encodes assignments** — A unit-capacity edge from a cow to a barn means that cow can take that barn. Capacities on the barn-to-sink edges enforce the occupancy limit. A flow of N saturates every cow, proving a feasible assignment exists.

3. **B is small** — With B ≤ 20, the number of windows to try per spread is B − k + 1 ≤ 20. The flow network has at most 1 + 1000 + 20 + 1 = 1022 nodes, and Dinic runs in microseconds on that scale.

**Worked example** (sample: N=6, B=4, spread k=2)

| Window | Result |
|--------|--------|
| ranks 1–2 | Flow = 6, feasible |
| ranks 2–3 | Flow = 6, feasible |
| ranks 3–4 | Flow < 6, not feasible |

k=1 fails (each cow would need her top choice, but barn capacities cannot absorb all 6). k=2 passes at windows 1–2 and 2–3, so the answer is 2.

## Code

```cpp
struct Edge {
  int to, rev, cap;
};
```

The adjacency element for Dinic: destination, index of the reverse edge, and remaining capacity.

```cpp
class Dinic {
public:
  vector<vector<Edge>> graph;
  vector<int> level, iterator;
  int sink;
```

Fields: the residual graph, BFS level marker, pointer for the current DFS pass, and the sink index (unused class member kept for uniformity).

```cpp
  void addEdge(int from, int to, int cap) {
    graph[from].push_back({to, (int)graph[to].size(), cap});
    graph[to].push_back({from, (int)graph[from].size() - 1, 0});
  }
```

Insert a forward edge and its reverse with zero capacity. The `rev` index lets the augment loop jump to the reverse edge in O(1).

```cpp
  bool bfs(int source, int sink) {
    fill(level.begin(), level.end(), -1);
    queue<int> q;
    level[source] = 0;
    q.push(source);
    while (!q.empty()) {
      int current = q.front(); q.pop();
      for (Edge &e : graph[current]) {
        if (e.cap > 0 && level[e.to] < 0) {
          level[e.to] = level[current] + 1;
          q.push(e.to);
        }
      }
    }
    return level[sink] >= 0;
  }
```

Layer the residual graph with BFS. Only edges that still carry capacity are traversed. Returns true when the sink is reachable.

```cpp
  int dfs(int current, int sink, int flow) {
    if (current == sink) return flow;
    for (int &i = iterator[current]; i < (int)graph[current].size(); i++) {
      Edge &e = graph[current][i];
      if (e.cap > 0 && level[current] + 1 == level[e.to]) {
        int pushed = dfs(e.to, sink, min(flow, e.cap));
        if (pushed > 0) {
          e.cap -= pushed;
          graph[e.to][e.rev].cap += pushed;
          return pushed;
        }
      }
    }
    return 0;
  }
```

Push flow along a level‑respecting path from current to sink. The `iterator` array skips saturated edges across recursive calls.

```cpp
  int maxFlow(int source, int sink) {
    int flow = 0;
    while (bfs(source, sink)) {
      fill(iterator.begin(), iterator.end(), 0);
      int pushed;
      while ((pushed = dfs(source, sink, INF)) > 0) {
        flow += pushed;
      }
    }
    return flow;
  }
```

Repeat BFS–DFS rounds until the network is saturated. Each BFS resets the edge iterators.

```cpp
char inputBuffer[500000];
int inputLen;
int scanPos;

int nextInt() {
  while (scanPos < inputLen && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) {
    scanPos++;
  }
  int value = 0;
  while (scanPos < inputLen && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    value = value * 10 + inputBuffer[scanPos] - firstDigitValue;
    scanPos++;
  }
  return value;
}
```

Read the whole input into one buffer, then scan integers in a single pass. Skips non‑digit characters (whitespace and newlines) and builds each integer by left‑shifting the previous digit.

```cpp
char outputBuffer[1500000];
int outputLen;

void flushOutput() {
  fwrite(outputBuffer, 1, outputLen, stdout);
  outputLen = 0;
}
```

Output buffer flushed as one system call. Keeps the write layer fast when the output is tiny (only one number plus a newline).

```cpp
  int lowRange = 0;
  int highRange = barnCount;
  while (lowRange < highRange) {
    int midRange = (lowRange + highRange) / 2;
    bool feasible = false;
    for (int start = 1; start + midRange - 1 <= barnCount; start++) {
      if (canAssign(start, start + midRange - 1)) {
        feasible = true;
        break;
      }
    }
    if (feasible) {
      highRange = midRange;
    } else {
      lowRange = midRange + 1;
    }
  }
```

Binary search on the range size. `canAssign` constructs a Dinic graph for window [lowRank, highRank] and returns true when max flow equals N.

```cpp
bool canAssign(int lowRank, int highRank) {
  int nodeCount = 1 + cowCount + barnCount + 1;
  int source = 0;
  int sink = nodeCount - 1;
  Dinic dinic(nodeCount);
  for (int cow = 0; cow < cowCount; cow++) {
    dinic.addEdge(source, 1 + cow, 1);
    for (int rank = lowRank; rank <= highRank; rank++) {
      int barnIndex = cowPreference[cow][rank - 1] - 1;
      dinic.addEdge(1 + cow, 1 + cowCount + barnIndex, 1);
    }
  }
  for (int barn = 0; barn < barnCount; barn++) {
    dinic.addEdge(1 + cowCount + barn, sink, barnCapacity[barn]);
  }
  return dinic.maxFlow(source, sink) == cowCount;
}
```

Build a source‑cow‑barn‑sink network. Each cow gets one unit of flow from the source. Each cow connects to every barn that falls in the current rank window. Barn capacities limit the total flow into the sink. If the flow equals the number of cows, the window works.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Input + parse | O(N B + B) | O(N B) |
| Binary search (log B rounds) | O(log B × (B − k + 1) × Dinic) | O(N B) per round |
| Dinic per window | O(E √V) ≈ O((N B + B) √(N + B)) | O(V + E) |
| Output | O(1) | O(1) |

Total: O(log B × B × E √V). With N ≤ 1000, B ≤ 20, the flow network is tiny (≈ 1000 edges, 1022 nodes), and Dinic finishes in microseconds. A naive search over all windows without binary search (O(B²) checks) would also be fast enough, but the binary search trims it to O(log B) checks.