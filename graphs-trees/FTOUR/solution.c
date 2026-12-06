#include <stdio.h>
#include <string.h>

#define MAXN 8005
#define MAXM 20010

int head[MAXN], to[MAXM], nxt[MAXM], eidx, edgeA[MAXM];
int dist[MAXN][2], parentNode[MAXN][2], parentParity[MAXN][2], path[MAXN];
int queueNode[MAXN * 2], queueParity[MAXN * 2], seenNode[MAXN];
int bestLen, bestPath[MAXN], bestSz;
int N, M, found;

void addEdge(int a, int b) {
    to[eidx] = b; nxt[eidx] = head[a]; head[a] = eidx; edgeA[eidx] = a;
    eidx++;
}

void reconstruct(int u, int v) {
    int nodes[MAXN], sz = 0;
    int cur = v, parity = 1;
    while (cur != u || parity != 0) {
        nodes[sz++] = cur;
        int previous = parentNode[cur][parity];
        parity = parentParity[cur][parity];
        cur = previous;
    }
    nodes[sz++] = u;
    bestSz = 0;
    for (int i = sz - 1; i >= 0; i--) bestPath[bestSz++] = nodes[i];
}

int is_simple(void) {
    memset(seenNode, 0, N * sizeof(int));
    for (int i = 0; i < bestSz; i++) {
        if (seenNode[bestPath[i]]) return 0;
        seenNode[bestPath[i]] = 1;
    }
    return 1;
}

void bfsSkipEdge(int u, int v, int skipE) {
    memset(dist, -1, 2 * N * sizeof(int));
    int qh = 0, qt = 0;
    dist[u][0] = 0;
    queueNode[qt] = u; queueParity[qt] = 0; qt++;
    int limit = (bestLen == 0x3f3f3f3f) ? N : (bestLen - 2);
    while (qh < qt) {
        int x = queueNode[qh], parity = queueParity[qh];
        qh++;
        if (x == v && parity == 1) {
            int len = dist[x][parity] + 1;
            if (len < bestLen) {
                bestLen = len;
                reconstruct(u, v);
                if (!is_simple()) bestLen = 0x3f3f3f3f;
                else if (len == 2) found = 1;
            }
            return;
        }
        if (dist[x][parity] >= limit) continue;
        for (int e = head[x]; e != -1; e = nxt[e]) {
            if (e == skipE || (e ^ 1) == skipE) continue;
            int y = to[e], nextParity = parity ^ 1;
            if (dist[y][nextParity] == -1) {
                dist[y][nextParity] = dist[x][parity] + 1;
                parentNode[y][nextParity] = x;
                parentParity[y][nextParity] = parity;
                queueNode[qt] = y; queueParity[qt] = nextParity; qt++;
            }
        }
    }
}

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