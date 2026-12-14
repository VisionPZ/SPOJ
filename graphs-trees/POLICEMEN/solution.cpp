#include <cstdio>
#include <vector>

int main() {
    int n = 0;
    if (scanf("%d", &n) != 1) return 0;
    std::vector<std::vector<int>> adj(n + 1);
    for (int i = 0; i < n - 1; ++i) {
        int u = 0;
        int v = 0;
        if (scanf("%d %d", &u, &v) != 2) return 0;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    int log = 1;
    while ((1 << log) <= n) ++log;
    std::vector<std::vector<int>> up(log, std::vector<int>(n + 1, 1));
    std::vector<int> depth(n + 1, 0);
    std::vector<char> seen(n + 1, 0);
    std::vector<int> order;
    order.reserve(n);
    order.push_back(1);
    seen[1] = 1;
    for (int idx = 0; idx < static_cast<int>(order.size()); ++idx) {
        int u = order[idx];
        for (int v : adj[u]) {
            if (seen[v]) continue;
            seen[v] = 1;
            depth[v] = depth[u] + 1;
            up[0][v] = u;
            order.push_back(v);
        }
    }
    for (int k = 1; k < log; ++k)
        for (int v = 1; v <= n; ++v)
            up[k][v] = up[k - 1][up[k - 1][v]];
    int q = 0;
    if (scanf("%d", &q) != 1) return 0;
    for (int i = 0; i < q; ++i) {
        int a = 0;
        int b = 0;
        if (scanf("%d %d", &a, &b) != 2) return 0;
        if (depth[b] > depth[a]) {
            printf("NO\n");
            continue;
        }
        int x = a;
        int y = b;
        int diff = depth[x] - depth[y];
        for (int k = 0; k < log; ++k)
            if ((diff >> k) & 1) x = up[k][x];
        if (x != y) {
            for (int k = log - 1; k >= 0; --k)
                if (up[k][x] != up[k][y]) {
                    x = up[k][x];
                    y = up[k][y];
                }
            x = up[0][x];
        }
        printf("YES %d\n", x);
    }
    return 0;
}
