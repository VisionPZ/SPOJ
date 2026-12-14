#include <cstdio>
#include <vector>

int main() {
    int n1, n2, d;
    while (true) {
        if (scanf("%d", &n1) != 1) break;
        if (scanf("%d", &n2) != 1) break;
        if (scanf("%d", &d) != 1) break;
        if (n1 == 0 && n2 == 0 && d == 0) break;
        int n = n1 + n2;
        std::vector<std::vector<int>> adj(n);
        std::vector<int> indeg(n, 0);
        for (int i = 0; i < d; ++i) {
            int x, y;
            if (scanf("%d", &x) != 1) return 0;
            if (scanf("%d", &y) != 1) return 0;
            --x;
            --y;
            adj[y].push_back(x);
            ++indeg[x];
        }
        std::vector<int> order;
        order.reserve(n);
        std::vector<int> pending;
        for (int v = 0; v < n; ++v) {
            if (indeg[v] == 0) pending.push_back(v);
        }
        while (!pending.empty()) {
            int v = pending.back();
            pending.pop_back();
            order.push_back(v);
            for (int u : adj[v]) {
                if (--indeg[u] == 0) pending.push_back(u);
            }
        }
        std::vector<int> color(n, 0);
        for (int v = n1; v < n; ++v) color[v] = 1;
        int best = n + 2;
        for (int start = 0; start < 2; ++start) {
            std::vector<int> level(n);
            for (int v = 0; v < n; ++v) level[v] = (color[v] == start) ? 1 : 2;
            int highest = 0;
            for (int v : order) {
                if (level[v] > highest) highest = level[v];
                for (int u : adj[v]) {
                    int candidate = level[v] + (color[v] != color[u] ? 1 : 0);
                    if (candidate > level[u]) level[u] = candidate;
                }
            }
            if (highest < best) best = highest;
        }
        printf("%d\n", best + 1);
    }
    return 0;
}
