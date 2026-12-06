# FTOUR — Free Tour (SPOJ)

<https://www.spoj.com/problems/FTOUR>

## Problem

An area map has N cities connected by M two-way roads. A tour is a simple cycle that starts at any city, visits other cities (each at most once), and returns to the start. The tour must use an even number of roads. Find the shortest even cycle, or report that none exists.

**Input** — integer t ≤ 5 (number of maps), then for each map: N, M, then M lines with two integers a b (road between city a and city b). A blank line separates successive maps.

**Output** — for each map, either "-1" if no even cycle exists, or the number of roads in a shortest even cycle on one line, followed by the cycle listing the cities in order on the next line (first and last city the same).

| Constraint | Value |
|---|---|
| N (cities) | 1 … 8000 |
| M (roads) | 0 … 10000 |
| t (maps) | ≤ 5 |
| Time limit | 1 s |
| Memory limit | 256 MB |

**Sample**

```
Input:
2

3 3
1 2
2 3
3 1

4 4
1 2
2 3
3 4
4 1

Output:
-1
4
1 2 3 4 1
```

Map 1 is a triangle (odd cycle). Map 2 is a 4-cycle (even).

## Idea

Imagine cutting a single road and checking whether the two cities it connects are still linked by another path — if they are, the detour plus the cut road forms a cycle. Try every road as the cut; the shortest even cycle found this way wins.

The real algorithm is BFS per edge. For each edge (u, v), temporarily remove it, run BFS from u to find the shortest path to v, and check whether the cycle length (BFS distance + 1) is even. The bookkeeping updates the global minimum. An edge in a triangle yields BFS distance 2 and cycle length 3 (odd, ignored); an edge in a 4-cycle yields distance 3 and cycle length 4 (even, accepted). A 4-cycle is the shortest possible since simple graphs have no 2-cycles.

## Why It Works

1. Every simple cycle can be split into an edge (u, v) plus a path from u to v that avoids that edge. Removing (u, v) and running BFS from u recovers the shortest such path.
2. The shortest cycle through a given edge is therefore found by one BFS from that edge's endpoint. Scanning all edges yields the global minimum.
3. BFS in unweighted graphs finds shortest paths, so the first visit to v gives the minimal cycle through (u, v).
4. Evenness is the parity check on (BFS distance + 1). The 2-cycle case (BFS distance 1) cannot arise in a simple graph because that would require two parallel edges.
5. Early stopping: once a cycle of length 4 is found, no shorter even cycle exists, and the search halts.

## Code

```c
#include <stdio.h>
#include <string.h>
```

**Header block.** Standard IO and memory operations.

```c
#define MAXN 8005
#define MAXM 20010

int head[MAXN], to[MAXM], nxt[MAXM], eidx, edgeA[MAXM];
int dist[MAXN], parent[MAXN], path[MAXN], q[MAXN];
int bestLen, bestPath[MAXN], bestSz;
int N, M, found;
```

**Globals.** Adjacency list (head, to, nxt), edge index counter, source endpoint per edge (edgeA), BFS state (dist, parent, q), best known cycle (bestLen, bestPath, bestSz), and early-stop flag.

```c
void addEdge(int a, int b) {
    to[eidx] = b; nxt[eidx] = head[a]; head[a] = eidx; edgeA[eidx] = a;
    eidx++;
}
```

**Edge insertion.** Appends a directed edge to a's adjacency list; stores a in edgeA for later iteration. Both directions are added by paired calls.

```c
void reconstruct(int u, int v) {
    int p[MAXN], sz = 0;
    int cur = v;
    while (cur != u) {
        p[sz++] = cur;
        cur = parent[cur];
    }
    p[sz++] = u;
    bestSz = 0;
    for (int i = sz - 1; i >= 0; i--) bestPath[bestSz++] = p[i];
}
```

**Path reconstruction.** Walks parent pointers from v up to u, then reverses so the path reads u → … → v.

```c
void bfsSkipEdge(int u, int v, int skipE) {
    memset(dist, -1, N * sizeof(int));
    memset(parent, -1, N * sizeof(int));
    int qh = 0, qt = 0;
    dist[u] = 0;
    q[qt++] = u;
    int limit = (bestLen == 0x3f3f3f3f) ? N : (bestLen - 2);
    while (qh < qt) {
        int x = q[qh++];
        if (dist[x] >= limit) continue;
        for (int e = head[x]; e != -1; e = nxt[e]) {
            if (e == skipE || (e ^ 1) == skipE) continue;
            int y = to[e];
            if (dist[y] == -1) {
                dist[y] = dist[x] + 1;
                parent[y] = x;
                if (y == v) {
                    int len = dist[v] + 1;
                    if (len % 2 == 0 && len < bestLen) {
                        bestLen = len;
                        reconstruct(u, v);
                        if (len == 2) found = 1;
                    }
                    return;
                }
                q[qt++] = y;
            }
        }
    }
}
```

**BFS excluding one edge.** Runs BFS from u toward v while skipping the directed edge at skipE and its reverse (skipE ^ 1). The bound (bestLen − 2) prunes levels that cannot beat the current best. When v is reached, BFS returns the shortest path; the cycle length is dist[v] + 1. The routine returns as soon as v is found (BFS property: first visit is shortest).

```c
int main() {
    int t; scanf("%d", &t);
    while (t--) {
        scanf("%d%d", &N, &M);
        memset(head, -1, N * sizeof(int));
        eidx = 0;
        for (int i = 0; i < M; i++) {
            int a, b; scanf("%d%d", &a, &b); a--; b--;
            addEdge(a, b); addEdge(b, a);
        }
        bestLen = 0x3f3f3f3f; bestSz = 0; found = 0;
        for (int e = 0; e < eidx && !found; e += 2) {
            int a = edgeA[e], b = to[e];
            bfsSkipEdge(a, b, e);
        }
        if (bestLen == 0x3f3f3f3f) {
            puts("-1");
        } else {
            printf("%d\n", bestLen);
            for (int i = 0; i < bestSz; i++) {
                if (i) putchar(' ');
                printf("%d", bestPath[i] + 1);
            }
            printf(" %d\n", bestPath[0] + 1);
        }
    }
    return 0;
}
```

**Main loop.** Reads each map, builds the adjacency list, then iterates over every edge (step by 2 to process each undirected edge once). The `found` flag stops early if a 4-cycle was found. Output is either -1 or the cycle length and path.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Adjacency construction | O(N + M) | O(N + M) |
| BFS per edge (up to M runs) | O(M (N + M)) | O(N) per BFS |
| **Total (worst case)** | **O(M (N + M))** | **O(N + M)** |

In the worst case (no even cycle, M near 10000, N near 8000), the algorithm runs BFS from every edge, visiting up to 180M edge-slots. In practice, sparse graphs have few edges, and a short even cycle (length 4) stops the search immediately. The single BFS per edge scans only until the target v is found or the depth bound prunes it.

A naive approach (enumerate all cycles in the graph) would explore an exponential number of paths; this edge-removal BFS trades exhaustiveness for O(M (N + M)) worst-case work by testing each edge independently.