#include <cstdio>
#include <queue>
#include <vector>

int main() {
    int d;
    if (scanf("%d", &d) != 1) return 0;
    const long long mod = 1000000007LL;
    while (d-- > 0) {
        int c, b, s, t;
        if (scanf("%d %d %d %d", &c, &b, &s, &t) != 4) return 0;
        std::vector<std::vector<int>> adj(c + 1);
        std::vector<int> indeg(c + 1, 0);
        for (int i = 0; i < b; ++i) {
            int x, y;
            if (scanf("%d %d", &x, &y) != 2) return 0;
            adj[x].push_back(y);
            ++indeg[y];
        }
        std::vector<int> order;
        order.reserve(c);
        std::queue<int> ready;
        for (int v = 1; v <= c; ++v) {
            if (indeg[v] == 0) ready.push(v);
        }
        while (!ready.empty()) {
            int u = ready.front();
            ready.pop();
            order.push_back(u);
            for (int v : adj[u]) {
                --indeg[v];
                if (indeg[v] == 0) ready.push(v);
            }
        }
        std::vector<long long> ways(c + 1, 0);
        ways[s] = 1;
        for (int u : order) {
            if (ways[u] == 0) continue;
            for (int v : adj[u]) {
                ways[v] += ways[u];
                if (ways[v] >= mod) ways[v] -= mod;
            }
        }
        printf("%lld\n", ways[t]);
    }
    return 0;
}
