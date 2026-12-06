# ANGELS — Angels and Devils (SPOJ)

<https://www.spoj.com/problems/ANGELS>

## Problem

A grid of X × Y unit squares. Some squares belong to the Devil (`D`), some
are heavenly and already occupied by an angel (`A`, opaque walls), the rest
are heavenly and vacant (`H`, transparent walls). A fighter placed in a
vacant heavenly room cannot see any other fighter in the four cardinal
directions (N, S, E, W), though angels block line-of-sight. Find the
maximum number of fighters that can be placed.

**Input** — integer t (test cases), then for each: X ≤ 300, Y ≤ 300, then
X lines of Y space-separated letters from `{H, A, D}`.

**Output** — one integer per test case: the maximum number of fighters.

| Constraint | Value |
|---|---|
| X, Y (grid size) | 1 … 300 |
| t (test cases) | unspecified |
| Time limit | 7 s |
| Source limit | 30000 B |

**Sample**

```
Input:
1
4 7
H H H H H H H
H H H H H H H
H H H H H H H
H H H H H H H

Output:
4
```

A 4×7 grid of all `H`: each row is one group, each column is one group.
Maximum matching is min(4, 7) = 4.

## Idea

Each heavenly vacant cell is a potential edge between a row and a column.
Because angels block visibility, they split a row (or column) into
independent segments — cells left of an angel cannot see cells right of it.
Treat each continuous segment of a row as a distinct "row group", and each
continuous segment of a column as a distinct "column group".

Place a fighter at `(i, j)` ↔ match the row-group of `(i, j)` to the
column-group of `(i, j)`. One fighter per group (no two fighters can share a
row-group or column-group). This is maximum bipartite matching, solved with
Dinic's max flow on a unit-capacity graph.

## Why It Works

1. Two fighters in the same row segment can see each other (no angel
   blocking), so at most one per row-group.
2. Two fighters in the same column segment can see each other, so at most
   one per column-group.
3. An `A` cell blocks vision — cells on either side are in different
   groups.
4. A `D` cell is unusable so it contributes no edge.
5. Every fighter corresponds to a matching between a row-group and a
   column-group. A matching edge is a cell where a fighter sits.
6. Maximum matching = maximum fighters. Dinic on a unit-capacity bipartite
   graph runs in O(E √V) time.

## Code

```c
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
```

**Standard headers.** IO, memory operations, boolean type.

```c
#define MAXRC 300
#define MAXV 602
#define MAXE 200000
int eidx, to[MAXE], cap[MAXE], nxt[MAXE], head[MAXV];
```

**Graph storage.** Adjacency list with edge-based arrays. MAXV = max row
groups + col groups + 2 (source + sink). MAXE = 2 × (source-to-row + col-to-sink
+ H-cell edges) = 2 × (300 + 300 + 90000) = 181200, rounded up.

```c
void addEdge(int u, int v, int c) {
    to[eidx] = v; cap[eidx] = c; nxt[eidx] = head[u]; head[u] = eidx++;
    to[eidx] = u; cap[eidx] = 0; nxt[eidx] = head[v]; head[v] = eidx++;
}
```

**Directed edge + reverse.** Standard Dinic adjacency with back-edges for
residual capacity.

```c
int q[MAXV], dist[MAXV], work[MAXV];
```

**BFS/Dinic state.** Queue, level graph, current-edge pointer.

```c
bool bfs(int s, int t) {
    memset(dist, -1, sizeof(int) * (t + 1));
    int qh = 0, qt = 0;
    dist[s] = 0;
    q[qt++] = s;
    while (qh < qt) {
        int u = q[qh++];
        for (int e = head[u]; e != -1; e = nxt[e]) {
            if (cap[e] && dist[to[e]] == -1) {
                dist[to[e]] = dist[u] + 1;
                q[qt++] = to[e];
            }
        }
    }
    return dist[t] != -1;
}
```

**Level graph BFS.** Builds a DAG of edges that can carry flow. Returns
whether the sink is reachable.

```c
int dfs(int u, int t, int f) {
    if (u == t) return f;
    for (int e = work[u]; e != -1; e = nxt[e]) {
        if (cap[e] && dist[to[e]] == dist[u] + 1) {
            int ret = dfs(to[e], t, f < cap[e] ? f : cap[e]);
            if (ret) {
                cap[e] -= ret;
                cap[e ^ 1] += ret;
                work[u] = e;
                return ret;
            }
        }
        work[u] = nxt[e];
    }
    return 0;
}
```

**DFS with current-edge pointer.** Finds blocking flow along the level
graph. `work[u]` advances through edges so each edge is examined at most
once per BFS phase.

```c
int dinic(int s, int t) {
    int flow = 0;
    while (bfs(s, t)) {
        memcpy(work, head, sizeof(int) * (t + 1));
        while (1) {
            int f = dfs(s, t, 1 << 30);
            if (!f) break;
            flow += f;
        }
    }
    return flow;
}
```

**Dinic's algorithm.** Repeated BFS + DFS phases until the sink is
unreachable. Each unit of flow corresponds to one matched fighter.

```c
char grid[MAXRC][MAXRC + 1];
int rowId[MAXRC][MAXRC], colId[MAXRC][MAXRC];
```

**Grid storage.** Characters H/A/D. `rowId[i][j]` / `colId[i][j]` store the
row-group and column-group index for each cell.

```c
int main() {
    int t; scanf("%d", &t);
    while (t--) {
        int R, C; scanf("%d %d", &R, &C);
        for (int i = 0; i < R; i++)
            for (int j = 0; j < C; j++)
                scanf(" %c", &grid[i][j]);
```

**Read grid.** Space-separated single-character entries. The `%c` with
leading space skips whitespace.

```c
        int nrow = 0;
        for (int i = 0; i < R; i++) {
            nrow++;
            for (int j = 0; j < C; j++) {
                if (grid[i][j] == 'A') nrow++;
                else if (grid[i][j] == 'H') rowId[i][j] = nrow - 1;
            }
        }
```

**Assign row groups.** Each row starts one group. Every angel increments the
group count (split). Each `H` gets the current group index.

```c
        int ncol = 0;
        for (int j = 0; j < C; j++) {
            ncol++;
            for (int i = 0; i < R; i++) {
                if (grid[i][j] == 'A') ncol++;
                else if (grid[i][j] == 'H') colId[i][j] = ncol - 1;
            }
        }
```

**Assign column groups.** Same logic but scan column-wise.

```c
        int V = nrow + ncol + 2;
        int S = 0, T = V - 1;
        eidx = 0;
        memset(head, -1, sizeof(int) * V);

        for (int i = 0; i < nrow; i++) addEdge(S, 1 + i, 1);
        for (int j = 0; j < ncol; j++) addEdge(1 + nrow + j, T, 1);

        for (int i = 0; i < R; i++)
            for (int j = 0; j < C; j++)
                if (grid[i][j] == 'H')
                    addEdge(1 + rowId[i][j], 1 + nrow + colId[i][j], 1);

        printf("%d\n", dinic(S, T));
    }
    return 0;
}
```

**Build flow network and solve.** Source → row groups (capacity 1), column
groups → sink (capacity 1), each `H` cell is an edge from its row-group to
its column-group (capacity 1). Dinic finds the max flow = max fighters.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Assign row/col groups | O(X Y) | O(X Y) |
| Build graph | O(X Y + nrow + ncol) | O(E) |
| Dinic max flow | O(E √V) | O(V + E) |
| **Total** | **O(X Y)** dominant | **O(V + E)** |

Worst case: 300×300 all `H` → V = 602, E ≈ 90600. Dinic on unit capacities
runs in O(E √V) ≈ 90600 × 25 ≈ 2.3M operations, well within 7 s.

A direct DFS-based bipartite matching (Kuhn-Munkres / Hungarian) would also
work, but Dinic is simpler to implement correctly for worst-case grids.