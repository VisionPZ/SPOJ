# ARCHPLG — The Archipelago (SPOJ)

<https://www.spoj.com/problems/ARCHPLG/>

## Problem

A set of rectangular islands contains terminals and restricted rectangular areas. The shortest journey from a start terminal to a goal terminal uses ferries between islands and walks across islands. Walking follows the straight line (Euclidean) between each pair of consecutive waypoints and cannot enter a restricted area. Walking times on an island are summed and then rounded up to the nearest integer. Each ferry crossing has a given integer time.

**Input.** A test count `t`, then per test: island count `n` (≤ 1000); each island has a name, width `w` and height `h` (≤ 250), terminal count `b` (≤ 10), each terminal has a name and coordinates, restricted area count `F` (< 20), each area is an axis-aligned open rectangle `(xl,yd)-(xr,yu)` with `0 ≤ xl < xr ≤ 250` and `0 ≤ yd < yu ≤ 250`; then ferry connection count `m` (≤ 100000), each gives two terminal+island pairs and an integer crossing time; finally start terminal+island and goal terminal+island.

**Output.** For each test: `case nr Y`, total travel time, then the route listing terminals and walking waypoints, then a blank line.

| Constraint | Value |
|------------|-------|
| Islands | ≤ 1000 |
| Terminals per island | ≤ 10 |
| Terminal total | ≤ 10000 |
| Ferry connections | ≤ 100000 |
| Grid dimension | ≤ 250 |
| Restricted areas per island | < 20 |
| Time limit | 40 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

**Sample**

```
Input:
1
3
W1
8 7
2
Lindos 4 0
Kamejros 4 7
3
2 1 6 2
2 3 6 4
2 5 6 6
W2
14 12
2
Malia 14 1
Knossos 1 12
5
2 6 10 10
11 1 12 6
8 1 10 5
11 7 12 9
3 2 5 4
W3
1 1
1
Korkyra 0 0
0
2
Kamejros W1 Knossos W2 100
Malia W2 Korkyra W3 100
Korkyra W3 Lindos W1

Output:
case 1 Y
230
Korkyra W3
Malia W2
12 6
11 7
10 10
Knossos W2
Kamejros W1
2 6
2 1
Lindos W1

```

## Idea

The walking distance on an island is the shortest Euclidean path between two terminals that stays outside every restricted rectangle. In the plane with axis-aligned rectangular obstacles, the shortest Euclidean path between two points passes through obstacle vertices. Build a visibility graph whose nodes are terminals plus the four corners of every restricted rectangle. Two nodes connect by a straight edge if the segment does not enter any rectangle's interior. The edge weight is the Euclidean distance. 

The shortest path between any two terminals on the same island is the shortest path in this visibility graph. The waypoints printed in the route are the intermediate obstacle vertices visited along that path.

For the whole archipelago: every terminal across every island is a node. Walking edges between terminals on the same island carry the rounded-up walking time from the visibility graph. Ferry edges carry the given crossing time. A global Dijkstra from start terminal to goal terminal gives the total travel time and the sequence of terminals visited, and when two consecutive terminals share an island the walking waypoints are inserted into the output.

## Why It Works

1. **Visibility graph suffices for Euclidean shortest path.** In the plane with axis-aligned rectangular obstacles, any locally shortest path between two points must be a sequence of straight segments whose turning points are obstacle vertices. This is a known property of the shortest path problem with polygonal obstacles and the Euclidean metric.

2. **Segment-obstacle intersection test.** A parametric line segment `P + t*(Q-P)` intersects an open rectangle `(xl, xr) × (yd, yu)` when there exists `t ∈ (0,1)` such that both coordinates lie strictly inside. Testing `tmin < tmax` with `tmax > 0` and `tmin < 1` and checking the midpoint for strict containment catches grazing paths that only touch the boundary.

3. **Rounding.** The walking time on each island is the Euclidean length of the path, computed as the sum of Euclidean segment lengths. This sum is `⌈walked⌉` (rounded up to the nearest integer) before it enters the global graph. Ferries add integer times as given.

4. **Global shortest path.** The entire problem reduces to a graph with up to 10,000 nodes and up to 145,000 edges. Dijkstra's algorithm on this graph yields the optimal total travel time and the terminal sequence.

**Worked example for the sample.** On island W2, from Malia (14,1) to Knossos (1,12). The direct line crosses restricted area (11,1)-(12,6). The visibility graph finds the path via corners (12,6), (11,7), (10,10):

| Segment | Distance | Step total | Rounded |
|---------|----------|------------|---------|
| (14,1)→(12,6) | √(2²+5²)=√29 ≈ 5.385 | 5.385 | |
| (12,6)→(11,7) | √(1²+1²)=√2 ≈ 1.414 | 6.799 | |
| (11,7)→(10,10) | √(1²+3²)=√10 ≈ 3.162 | 9.961 | |
| (10,10)→(1,12) | √(9²+2²)=√85 ≈ 9.219 | 19.181 | 20 |

Ferries: Korkyra→Malia (100), Knossos→Kamejros (100). On W1 from (4,7) to (4,0) via (2,6),(2,1): √5+5+√5 ≈ 9.472 → 10. Total: 100+20+100+10 = 230.

## Code

```cpp
struct Scanner {
  char buf[1<<20];
  int pos, len;
  Scanner() { pos = len = 0; refill(); }
  void refill() { len = fread(buf, 1, sizeof(buf), stdin); pos = 0; }
  int nextInt() {
    while (pos < len && buf[pos] <= 32) pos++;
    if (pos >= len) refill();
    while (pos < len && buf[pos] <= 32) pos++;
    int v = 0, sgn = 1;
    if (buf[pos] == '-') { sgn = -1; pos++; }
    while (pos < len && buf[pos] >= '0') { v = v * 10 + (buf[pos] - 48); pos++; }
    return v * sgn;
  }
  void nextWord(char *out) {
    while (pos < len && buf[pos] <= 32) pos++;
    if (pos >= len) refill();
    while (pos < len && buf[pos] <= 32) pos++;
    int idx = 0;
    while (pos < len && buf[pos] > 32) out[idx++] = buf[pos++];
    out[idx] = 0;
  }
};
```
Fast bulk-read scanner that reads the whole stdin into a 1 MiB buffer and parses integers and words on demand without allocating per token.

```cpp
bool intersectInterior(int x1, int y1, int x2, int y2, int xl, int yd, int xr, int yu) {
  if (xl >= xr || yd >= yu) return false;
  double dx = x2 - x1;
  double dy = y2 - y1;
  double tmin = 0.0, tmax = 1.0;
  if (fabs(dx) < EPS) {
    if (x1 <= xl || x1 >= xr) return false;
  } else {
    double t1 = (xl - x1) / dx;
    double t2 = (xr - x1) / dx;
    if (t1 > t2) swap(t1, t2);
    if (t1 > tmin) tmin = t1;
    if (t2 < tmax) tmax = t2;
  }
  if (fabs(dy) < EPS) {
    if (y1 <= yd || y1 >= yu) return false;
  } else {
    double t1 = (yd - y1) / dy;
    double t2 = (yu - y1) / dy;
    if (t1 > t2) swap(t1, t2);
    if (t1 > tmin) tmin = t1;
    if (t2 < tmax) tmax = t2;
  }
  if (tmin < tmax && tmax > 0 && tmin < 1) {
    double t = (tmin + tmax) / 2;
    if (t > 0 && t < 1) {
      double px = x1 + dx * t;
      double py = y1 + dy * t;
      if (px > xl + EPS && px < xr - EPS && py > yd + EPS && py < yu - EPS) {
        return true;
      }
    }
  }
  return false;
}
```
A parametric Liang–Barsky intersection test with a midpoint strict-containment check. Returns true when the open segment enters the open rectangle `(xl,xr)×(yd,yu)`, which decides which node pairs are directly visible on an island.

```cpp
int roundUp(double val) {
  int r = (int)floor(val);
  if (val - r > EPS) return r + 1;
  return r;
}
```
Rounds a Euclidean walking distance up to the next integer, as the problem requires.

```cpp
bool segmentOk(int x1, int y1, int x2, int y2, int islandId) {
  IslandData &is = islands[islandId];
  for (int i = 0; i < is.obstacleCount; i++) {
    if (intersectInterior(x1, y1, x2, y2, is.xl[i], is.yd[i], is.xr[i], is.yu[i])) {
      return false;
    }
  }
  return true;
}
```
Checks whether the straight line between two points avoids every rectangle on the island. This is the visibility test used to build the island's internal graph.

```cpp
void runDijkstra(int start) {
  for (int i = 0; i < termCount; i++) {
    dijkstraDist[i] = INF;
    dijkstraPrev[i] = -1;
  }
  priority_queue<DijkstraState> pq;
  dijkstraDist[start] = 0;
  pq.push({start, 0});
  while (!pq.empty()) {
    DijkstraState cur = pq.top(); pq.pop();
    if (fabs(cur.dist - dijkstraDist[cur.node]) > EPS) continue;
    for (Edge &e : graph[cur.node]) {
      double nd = cur.dist + e.w;
      if (nd < dijkstraDist[e.to] - EPS) {
        dijkstraDist[e.to] = nd;
        dijkstraPrev[e.to] = cur.node;
        pq.push({e.to, nd});
      }
    }
  }
}
```
Global Dijkstra on the graph of all terminals (up to 10,000 nodes, up to 145,000 edges). Records the predecessor for output path reconstruction.

```cpp
bool segmentOk(int x1, int y1, int x2, int y2, int islandId) {
  IslandData &is = islands[islandId];
  for (int i = 0; i < is.obstacleCount; i++) {
    if (intersectInterior(x1, y1, x2, y2, is.xl[i], is.yd[i], is.xr[i], is.yu[i])) {
      return false;
    }
  }
  return true;
}
```
The same `segmentOk` call that guards every edge in the visibility graph. Both `addIslandEdges` and `getWaypoints` rebuild the obstacle-corner graph for an island and run Dijkstra on it using this same visibility test.

## Complexity

**Time.** For an island with `k` terminals and `f` restricted areas (`f < 20`), the visibility graph has at most `k + 4f` nodes (up to ~90). The inner Dijkstra from each terminal takes O((k+4f)²) for a dense graph, worst case 90² = 8100 operations per source. With up to 10 sources per island and 1000 islands, the total is well under 10⁸ operations. The global Dijkstra runs on up to 10⁴ nodes and 1.5×10⁵ edges, O((V+E)log V) ≈ 2×10⁵ operations.

**Memory.** The Scanner uses a 1 MiB input buffer. The island data uses O(n·f) ≈ 1000×20 = 20k rectangle records. The global graph uses O(V+E) ≈ 10⁴ nodes + 1.5×10⁵ edge entries.

A naive all-pairs-Mahattan-with-BFS alternative would process 62,500 cells per BFS and 10 BFS per island, totaling 625 million cell visits for 1000 islands — still feasible but slower and wrong for Euclidean distances. The visibility graph approach is asymptotically faster and handles the true Euclidean metric.