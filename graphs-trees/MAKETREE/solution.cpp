#include <cstdio>
#include <queue>
#include <vector>

int main() {
    int n = 0;
    int k = 0;
    if (std::scanf("%d %d", &n, &k) != 2) {
        return 0;
    }
    std::vector<std::vector<int>> adjacency(n + 1);
    std::vector<int> indegree(n + 1, 0);
    for (int a = 1; a <= k; ++a) {
        int w = 0;
        if (std::scanf("%d", &w) != 1) {
            return 0;
        }
        for (int j = 0; j < w; ++j) {
            int b = 0;
            if (std::scanf("%d", &b) != 1) {
                return 0;
            }
            adjacency[a].push_back(b);
            ++indegree[b];
        }
    }
    std::queue<int> ready;
    for (int v = 1; v <= n; ++v) {
        if (indegree[v] == 0) {
            ready.push(v);
        }
    }
    std::vector<int> order;
    order.reserve(n);
    while (!ready.empty()) {
        const int v = ready.front();
        ready.pop();
        order.push_back(v);
        for (const int next : adjacency[v]) {
            --indegree[next];
            if (indegree[next] == 0) {
                ready.push(next);
            }
        }
    }
    std::vector<int> parent(n + 1, 0);
    for (std::size_t i = 1; i < order.size(); ++i) {
        parent[order[i]] = order[i - 1];
    }
    for (int v = 1; v <= n; ++v) {
        std::printf("%d\n", parent[v]);
    }
    return 0;
}
