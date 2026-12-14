#include <cstdio>
#include <vector>
#include <algorithm>
#include <utility>

int main() {
    int n, m;
    if (std::scanf("%d %d", &n, &m) != 2) return 0;
    std::vector<int> head(n + 1, -1);
    std::vector<int> to(2 * m), nxt(2 * m);
    for (int i = 0; i < m; i++) {
        int u, v;
        if (std::scanf("%d %d", &u, &v) != 2) return 0;
        to[2 * i] = v;
        nxt[2 * i] = head[u];
        head[u] = 2 * i;
        to[2 * i + 1] = u;
        nxt[2 * i + 1] = head[v];
        head[v] = 2 * i + 1;
    }

    std::vector<int> tin(n + 1, 0), low(n + 1, 0), par(n + 1, 0), pe(n + 1, -1), it(n + 1, -1);
    std::vector<char> bridge(m, 0);
    int timer = 0;
    std::vector<int> stk;
    stk.reserve(n);
    for (int s = 1; s <= n; s++) {
        if (tin[s]) continue;
        tin[s] = low[s] = ++timer;
        it[s] = head[s];
        stk.push_back(s);
        while (!stk.empty()) {
            int v = stk.back();
            int e = it[v];
            if (e != -1) {
                it[v] = nxt[e];
                int u = to[e];
                if (pe[v] != -1 && e == (pe[v] ^ 1)) continue;
                if (!tin[u]) {
                    par[u] = v;
                    pe[u] = e;
                    tin[u] = low[u] = ++timer;
                    it[u] = head[u];
                    stk.push_back(u);
                } else if (tin[u] < low[v]) {
                    low[v] = tin[u];
                }
            } else {
                stk.pop_back();
                int p = par[v];
                if (p) {
                    if (low[v] < low[p]) low[p] = low[v];
                    if (low[v] > tin[p]) bridge[pe[v] >> 1] = 1;
                }
            }
        }
    }

    std::vector<int> comp(n + 1, -1);
    int cc = 0;
    std::vector<int> que;
    que.reserve(n);
    for (int s = 1; s <= n; s++) {
        if (comp[s] != -1) continue;
        comp[s] = cc;
        que.clear();
        que.push_back(s);
        for (std::size_t qi = 0; qi < que.size(); qi++) {
            int v = que[qi];
            for (int e = head[v]; e != -1; e = nxt[e]) {
                if (bridge[e >> 1]) continue;
                int u = to[e];
                if (comp[u] == -1) {
                    comp[u] = cc;
                    que.push_back(u);
                }
            }
        }
        cc++;
    }

    std::vector<int> bhead(cc, -1);
    std::vector<int> bto(cc > 1 ? 2 * (cc - 1) : 0);
    std::vector<int> bnxt(cc > 1 ? 2 * (cc - 1) : 0);
    int bec = 0;
    for (int e = 0; e < m; e++) {
        if (!bridge[e]) continue;
        int a = comp[to[2 * e]];
        int b = comp[to[2 * e + 1]];
        bto[bec] = b;
        bnxt[bec] = bhead[a];
        bhead[a] = bec++;
        bto[bec] = a;
        bnxt[bec] = bhead[b];
        bhead[b] = bec++;
    }

    std::vector<int> bpar(cc, -1), btin(cc, 0), btout(cc, 0), bit(cc, -1);
    int bt = 0;
    btin[0] = ++bt;
    bit[0] = bhead[0];
    stk.clear();
    stk.push_back(0);
    while (!stk.empty()) {
        int v = stk.back();
        int e = bit[v];
        if (e != -1) {
            bit[v] = bnxt[e];
            int u = bto[e];
            if (u == bpar[v]) continue;
            bpar[u] = v;
            btin[u] = ++bt;
            bit[u] = bhead[u];
            stk.push_back(u);
        } else {
            btout[v] = bt;
            stk.pop_back();
        }
    }

    std::vector<int> disc(n + 1, 0), low2(n + 1, 0), par2(n + 1, 0), pe2(n + 1, -1), it2(n + 1, -1);
    std::vector<char> isArt(n + 1, 0);
    std::vector<int> estack;
    std::vector<int> blockVerts;
    std::vector<int> blockStart;
    timer = 0;
    for (int s = 1; s <= n; s++) {
        if (disc[s]) continue;
        disc[s] = low2[s] = ++timer;
        par2[s] = 0;
        pe2[s] = -1;
        it2[s] = head[s];
        stk.clear();
        stk.push_back(s);
        int rootChildren = 0;
        while (!stk.empty()) {
            int v = stk.back();
            int e = it2[v];
            if (e != -1) {
                it2[v] = nxt[e];
                int u = to[e];
                if (pe2[v] != -1 && e == (pe2[v] ^ 1)) continue;
                if (!disc[u]) {
                    estack.push_back(e);
                    par2[u] = v;
                    pe2[u] = e;
                    disc[u] = low2[u] = ++timer;
                    it2[u] = head[u];
                    stk.push_back(u);
                    if (v == s) rootChildren++;
                } else if (disc[u] < disc[v]) {
                    estack.push_back(e);
                    if (disc[u] < low2[v]) low2[v] = disc[u];
                }
            } else {
                stk.pop_back();
                int p = par2[v];
                if (p) {
                    if (low2[v] < low2[p]) low2[p] = low2[v];
                    if (low2[v] >= disc[p]) {
                        if (p != s || rootChildren > 1) isArt[p] = 1;
                        blockStart.push_back(static_cast<int>(blockVerts.size()));
                        while (true) {
                            int ee = estack.back();
                            estack.pop_back();
                            blockVerts.push_back(to[ee]);
                            blockVerts.push_back(to[ee ^ 1]);
                            if (ee == pe2[v]) break;
                        }
                    }
                }
            }
        }
    }
    int nb = static_cast<int>(blockStart.size());

    std::vector<int> artNode(n + 1, -1);
    int artCount = 0;
    for (int v = 1; v <= n; v++) {
        if (isArt[v]) artNode[v] = nb + artCount++;
    }
    int total = nb + artCount;
    std::vector<int> bchead(total, -1);
    std::size_t capacity = blockVerts.size() > 1 ? 2 * blockVerts.size() : 2;
    std::vector<int> bcto(capacity), bcnxt(capacity);
    std::vector<int> mark(n + 1, 0);
    std::vector<int> blockOf(n + 1, -1);
    int bcec = 0;
    for (int b = 0; b < nb; b++) {
        int start = blockStart[b];
        int end = (b + 1 < nb) ? blockStart[b + 1] : static_cast<int>(blockVerts.size());
        for (int k = start; k < end; k++) {
            int v = blockVerts[k];
            if (mark[v] == b + 1) continue;
            mark[v] = b + 1;
            if (isArt[v]) {
                int a = artNode[v];
                bcto[bcec] = a;
                bcnxt[bcec] = bchead[b];
                bchead[b] = bcec++;
                bcto[bcec] = b;
                bcnxt[bcec] = bchead[a];
                bchead[a] = bcec++;
            } else {
                blockOf[v] = b;
            }
        }
    }

    int logCount = 1;
    while ((1 << logCount) <= total) logCount++;
    std::vector<std::vector<int>> up(logCount, std::vector<int>(total, 0));
    std::vector<int> depth(total, 0);
    std::vector<char> seen(total, 0);
    std::vector<int> order;
    order.reserve(total);
    seen[0] = 1;
    order.push_back(0);
    for (std::size_t qi = 0; qi < order.size(); qi++) {
        int v = order[qi];
        for (int e = bchead[v]; e != -1; e = bcnxt[e]) {
            int u = bcto[e];
            if (seen[u]) continue;
            seen[u] = 1;
            up[0][u] = v;
            depth[u] = depth[v] + 1;
            order.push_back(u);
        }
    }
    for (int k = 1; k < logCount; k++) {
        for (int v = 0; v < total; v++) up[k][v] = up[k - 1][up[k - 1][v]];
    }
    auto lca = [&](int a, int b) {
        if (depth[a] < depth[b]) std::swap(a, b);
        int diff = depth[a] - depth[b];
        for (int k = 0; k < logCount; k++) {
            if ((diff >> k) & 1) a = up[k][a];
        }
        if (a == b) return a;
        for (int k = logCount - 1; k >= 0; k--) {
            if (up[k][a] != up[k][b]) {
                a = up[k][a];
                b = up[k][b];
            }
        }
        return up[0][a];
    };

    std::vector<std::pair<long long, int>> edgeKey(m);
    for (int i = 0; i < m; i++) {
        int u = to[2 * i];
        int v = to[2 * i + 1];
        if (u > v) std::swap(u, v);
        edgeKey[i] = std::make_pair(static_cast<long long>(u) * (n + 1) + v, i);
    }
    std::sort(edgeKey.begin(), edgeKey.end());

    int q;
    if (std::scanf("%d", &q) != 1) return 0;
    for (int qi = 0; qi < q; qi++) {
        int type;
        if (std::scanf("%d", &type) != 1) return 0;
        if (type == 1) {
            int a, b, g1, g2;
            if (std::scanf("%d %d %d %d", &a, &b, &g1, &g2) != 4) return 0;
            int u = g1, v = g2;
            if (u > v) std::swap(u, v);
            long long key = static_cast<long long>(u) * (n + 1) + v;
            int lo = 0, hi = m - 1, eid = -1;
            while (lo <= hi) {
                int mid = (lo + hi) >> 1;
                if (edgeKey[mid].first == key) {
                    eid = edgeKey[mid].second;
                    break;
                }
                if (edgeKey[mid].first < key) lo = mid + 1;
                else hi = mid - 1;
            }
            if (eid < 0 || !bridge[eid]) {
                std::puts("da");
                continue;
            }
            int c1 = comp[g1], c2 = comp[g2];
            if (bpar[c1] == c2) std::swap(c1, c2);
            bool inA = btin[c2] <= btin[comp[a]] && btin[comp[a]] <= btout[c2];
            bool inB = btin[c2] <= btin[comp[b]] && btin[comp[b]] <= btout[c2];
            std::puts(inA != inB ? "ne" : "da");
        } else {
            int a, b, c;
            if (std::scanf("%d %d %d", &a, &b, &c) != 3) return 0;
            if (!isArt[c]) {
                std::puts("da");
                continue;
            }
            int x = isArt[a] ? artNode[a] : blockOf[a];
            int y = isArt[b] ? artNode[b] : blockOf[b];
            int z = artNode[c];
            int dxy = depth[x] + depth[y] - 2 * depth[lca(x, y)];
            int dxz = depth[x] + depth[z] - 2 * depth[lca(x, z)];
            int dzy = depth[z] + depth[y] - 2 * depth[lca(z, y)];
            std::puts(dxz + dzy == dxy ? "ne" : "da");
        }
    }
    return 0;
}
