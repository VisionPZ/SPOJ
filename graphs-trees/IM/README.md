# IM — Intergalactic Map (SPOJ)

<https://www.spoj.com/problems/IM/>

## Problem

Determine whether three fixed planets on an undirected map can be visited in order 1 -> 2 -> 3 without repeating any planet.

The input gives test cases. Each case starts with the planet count `N` and connection count `M`, followed by `M` pairs of connected planets. Planet 1 is Naboo, 2 is Tatooine, 3 is Coruscant. Output `YES` if a simple path links them in that order, or `NO` otherwise.

Constraints and limits for the task:

| item | bound |
|---|---|
| planets per case | `2` to `30011` |
| connections per case | up to `50011` |
| test cases | up to `20` |
| judge limit | 6000 ms, 1536 MB |

A naive search for the path visits all permutations of planets between the fixed stops, which explodes exponentially with the network size.

Sample input and output:

```
2
3 3
1 2
2 3
1 3
3 1
1 3
```

```
YES
NO
```

Case one has a direct path `1 - 2 - 3`. Case two connects only 1 and 3 with no way to visit planet 2.

## Idea

Find two vertex-disjoint routes from planet 2 to planet 1 and from planet 2 to planet 3, like running two independent scout ships that split up at Tatooine and each reach their destination through unshared territory. The combined route `1 -> ... -> 2 -> ... -> 3` visits no planet twice as long as the two paths share only planet 2.

Max flow with vertex splitting enforces the shared-only-at-2 constraint. Each planet becomes an entry node and an exit node with a one-unit capacity edge between them, so only one unit of flow can pass through any planet. A source injects two units of flow at planet 2, and the two terminals (planets 1 and 3) each draw one unit to a sink through their entry node. Every original connection becomes two directed edges of capacity 1 (one per direction) from the exit of one planet to the entry of the other. When the max flow reaches 2, both paths exist.

Dinic's algorithm finds the flow in O(E sqrt(V)) time, far below the 6-second limit for the largest graph.

## Why It Works

1. `split vertex into in-out with capacity 1` — Flow that passes through a planet must go from its entry to its exit through the capacity edge, limiting throughput to 1. A planet cannot route both the 2->1 path and the 2->3 path unless it is the shared planet 2.
2. `capacity 2 for planet 2` — Planet 2 is the branch point; both path segments start there, so its in-out edge gets capacity 2.
3. `source feeds planet 2` — Flow enters the network at planet 2, splits into two units, each following its route.
4. `planet 1 and 3 draw to sink` — Each terminal pulls one unit of flow, confirming a path reaches it.
5. `edge directions from outlet to inlet` — An undirected road (u,v) is replaced by u_out -> v_in and v_out -> u_in, each capacity 1, letting flow travel either way.

Key identifiers in the program:

| term | meaning |
|---|---|
| `graph` | adjacency list for the flow network |
| `addEdge` | adds a directed edge and its reverse residual edge |
| `bfs` | builds a level graph from source to sink (Dinic phase) |
| `dfs` | sends blocking flow through the level graph |
| `maxFlow` | runs Dinic iterations until no augmenting path remains |
| `source` | node 0, injects 2 units into planet 2 |
| `sink` | last node, draws 1 unit each from planets 1 and 3 |

Worked trace on sample case one (triangle 1-2-3): source injects 2 into node 2. One unit flows 2->2+V->1->sink (path 2 to 1). The other flows 2->2+V->3->sink (path 2 to 3). Combined route: 1<-2->3 reversed gives 1-2-3. Flow = 2, output YES.

## Code

**Dinic level graph (BFS).** `bfs` sets `level[source] = 0` and propagates to reachable neighbors through edges with remaining capacity.

```cpp
bool bfs(int s, int t) {
  for (int i = 0; i <= t; i++) level[i] = -1;
  level[s] = 0;
  int q[70000];
  int qh = 0, qt = 0;
  q[qt++] = s;
  while (qh < qt) {
    int v = q[qh++];
    for (int i = 0; i < (int)graph[v].size(); i++) {
      Edge e = graph[v][i];
      if (e.cap > 0 && level[e.to] < 0) {
        level[e.to] = level[v] + 1;
        q[qt++] = e.to;
      }
    }
  }
  return level[t] >= 0;
}
```

**Blocking flow (DFS).** `dfs` pushes flow along the level graph from v toward t, reducing edge capacities and adding to reverse edges for future augmentation. The `ptr[v]` cursor skips already-scanned edges across augmentations.

```cpp
int dfs(int v, int t, int f) {
  if (v == t) return f;
  for (int i = ptr[v]; i < (int)graph[v].size(); i = ++ptr[v]) {
    Edge e = graph[v][i];
    if (e.cap > 0 && level[v] + 1 == level[e.to]) {
      int pushed = dfs(e.to, t, min(f, e.cap));
      if (pushed > 0) {
        graph[v][i].cap -= pushed;
        graph[e.to][e.rev].cap += pushed;
        return pushed;
      }
    }
  }
  return 0;
}
```

**Network construction and max flow check.** Source connects to planet 2 with capacity 2. Vertex split edges enforce capacity 1 for all planets except 2 (capacity 2) and terminals 1,3 (no split, direct to sink). Each original road becomes two directed edges between planet outlets and inlets.

```cpp
    addEdge(source, 2, 2);
    addEdge(2, 2 + V, 2);
    for (int v = 1; v <= V; v++) {
      if (v == 1 || v == 2 || v == 3) continue;
      addEdge(v, v + V, 1);
    }
    for (int i = 0; i < E; i++) {
      int u = readInt();
      int v = readInt();
      if (u <= 0 || v <= 0 || u > V || v > V) continue;
      if (u != 1 && u != 3) addEdge(u + V, v, 1);
      if (v != 1 && v != 3) addEdge(v + V, u, 1);
    }
    addEdge(1, sink, 1);
    addEdge(3, sink, 1);
    int flow = maxFlow(source, sink);
    puts(flow == 2 ? "YES" : "NO");
```

**Fast integer reader.** `readInt` uses `getchar_unlocked` to parse digits faster than the standard stream extractor, matching the 6-second limit on up to 20 x 50011 edges.

```cpp
int readInt() {
  char c = 0;
  int x = 0;
  while (c <= 32) c = getchar_unlocked();
  while (c > 32) {
    x = x * 10 + (c - '0');
    c = getchar_unlocked();
  }
  return x;
}
```

## Complexity

| metric | cost |
|---|---|
| time | O(V + E * sqrt(V)) |
| space | O(V + E) |

Dinic processes at most sqrt(V) blocking-flow phases on a unit-capacity network. Each phase runs in O(E) time. The flow network has V split nodes plus 2 terminals plus source and sink, and E original edges become 4 directed flow edges (two directions plus their reverses). The 6-second limit leaves a 10x margin on the largest case.