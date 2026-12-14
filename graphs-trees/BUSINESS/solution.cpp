#include <cstdio>
#include <utility>
#include <vector>

int main() {
    std::vector<std::pair<int, int>> edges;
    std::vector<std::vector<int>> adj;
    std::vector<int> disc, low, parentEdge, nextEdge, childCount;
    std::vector<int> edgeStack, dfsStack;
    std::vector<std::vector<int>> blocks;
    std::vector<char> articulation;
    std::vector<int> mark;
    int caseNumber = 0;
    for (;;) {
        int m = 0;
        if (std::scanf("%d", &m) != 1 || m == 0) break;
        edges.assign(m, std::make_pair(0, 0));
        int maxVertex = 0;
        bool complete = true;
        for (int i = 0; i < m; ++i) {
            int s = 0, t = 0;
            if (std::scanf("%d %d", &s, &t) != 2) {
                complete = false;
                break;
            }
            edges[i] = std::make_pair(s, t);
            if (s > maxVertex) maxVertex = s;
            if (t > maxVertex) maxVertex = t;
        }
        if (!complete) break;
        const int n = maxVertex;
        adj.assign(n + 1, std::vector<int>());
        for (int i = 0; i < m; ++i) {
            adj[edges[i].first].push_back(i);
            adj[edges[i].second].push_back(i);
        }
        disc.assign(n + 1, 0);
        low.assign(n + 1, 0);
        parentEdge.assign(n + 1, -1);
        nextEdge.assign(n + 1, 0);
        childCount.assign(n + 1, 0);
        articulation.assign(n + 1, 0);
        edgeStack.clear();
        blocks.clear();
        int timer = 0;
        for (int root = 1; root <= n; ++root) {
            if (disc[root] != 0) continue;
            disc[root] = low[root] = ++timer;
            dfsStack.clear();
            dfsStack.push_back(root);
            while (!dfsStack.empty()) {
                int u = dfsStack.back();
                if (nextEdge[u] < static_cast<int>(adj[u].size())) {
                    int id = adj[u][nextEdge[u]++];
                    int w = edges[id].first == u ? edges[id].second : edges[id].first;
                    if (id == parentEdge[u]) continue;
                    if (disc[w] == 0) {
                        edgeStack.push_back(id);
                        parentEdge[w] = id;
                        ++childCount[u];
                        disc[w] = low[w] = ++timer;
                        dfsStack.push_back(w);
                    } else if (disc[w] < disc[u]) {
                        edgeStack.push_back(id);
                        if (disc[w] < low[u]) low[u] = disc[w];
                    }
                } else {
                    dfsStack.pop_back();
                    if (!dfsStack.empty()) {
                        int p = dfsStack.back();
                        if (low[u] < low[p]) low[p] = low[u];
                        if (low[u] >= disc[p]) {
                            if (parentEdge[p] != -1) articulation[p] = 1;
                            std::vector<int> vertices;
                            for (;;) {
                                int id = edgeStack.back();
                                edgeStack.pop_back();
                                vertices.push_back(edges[id].first);
                                vertices.push_back(edges[id].second);
                                if (id == parentEdge[u]) break;
                            }
                            blocks.push_back(std::move(vertices));
                        }
                    }
                }
            }
        }
        for (int v = 1; v <= n; ++v) {
            if (parentEdge[v] == -1 && childCount[v] > 1) articulation[v] = 1;
        }
        mark.assign(n + 1, -1);
        long long shafts = 0;
        unsigned long long ways = 1;
        for (int b = 0; b < static_cast<int>(blocks.size()); ++b) {
            int distinct = 0, cuts = 0;
            for (int v : blocks[b]) {
                if (mark[v] == b) continue;
                mark[v] = b;
                ++distinct;
                if (articulation[v] != 0) ++cuts;
            }
            if (cuts == 0) {
                if (distinct == 1) {
                    ++shafts;
                } else {
                    shafts += 2;
                    ways *= static_cast<unsigned long long>(distinct) *
                            static_cast<unsigned long long>(distinct - 1) / 2;
                }
            } else if (cuts == 1) {
                ++shafts;
                ways *= static_cast<unsigned long long>(distinct - 1);
            }
        }
        ++caseNumber;
        std::printf("Case %d: %lld %llu\n", caseNumber, shafts, ways);
    }
    return 0;
}
