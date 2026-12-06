#include <stdio.h>
#include <string.h>
#include <stdbool.h>

#define MAXRC 300
#define MAXV 91000
#define MAXE 300000

int eidx, to[MAXE], cap[MAXE], nxt[MAXE], head[MAXV];

void addEdge(int u, int v, int c) {
    to[eidx] = v; cap[eidx] = c; nxt[eidx] = head[u]; head[u] = eidx++;
    to[eidx] = u; cap[eidx] = 0; nxt[eidx] = head[v]; head[v] = eidx++;
}

int q[MAXV], dist[MAXV], work[MAXV];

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

int dfs(int u, int t, int f) {
    if (u == t) return f;
    while (work[u] != -1) {
        int e = work[u];
        if (cap[e] && dist[to[e]] == dist[u] + 1) {
            int ret = dfs(to[e], t, f < cap[e] ? f : cap[e]);
            if (ret) {
                cap[e] -= ret;
                cap[e ^ 1] += ret;
                return ret;
            }
        }
        work[u] = nxt[e];
    }
    return 0;
}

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

char grid[MAXRC][MAXRC + 1];
int rowId[MAXRC][MAXRC], colId[MAXRC][MAXRC];

int main() {
    int t; scanf("%d", &t);
    while (t--) {
        int R, C; scanf("%d %d", &R, &C);
        for (int i = 0; i < R; i++)
            for (int j = 0; j < C; j++)
                scanf(" %c", &grid[i][j]);

        int nrow = 0;
        for (int i = 0; i < R; i++) {
            nrow++;
            for (int j = 0; j < C; j++) {
                if (grid[i][j] == 'A') nrow++;
                else if (grid[i][j] == 'H') rowId[i][j] = nrow - 1;
            }
        }

        int ncol = 0;
        for (int j = 0; j < C; j++) {
            ncol++;
            for (int i = 0; i < R; i++) {
                if (grid[i][j] == 'A') ncol++;
                else if (grid[i][j] == 'H') colId[i][j] = ncol - 1;
            }
        }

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