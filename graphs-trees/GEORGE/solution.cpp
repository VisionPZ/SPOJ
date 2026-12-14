#include <algorithm>
#include <cstdio>
#include <queue>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

struct Edge {
    int to;
    int len;
    long long block;
};

int main() {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2) return 0;
    int a, b, k, g;
    if (scanf("%d %d %d %d", &a, &b, &k, &g) != 4) return 0;
    vector<int> route(g);
    for (int i = 0; i < g; i++) {
        if (scanf("%d", &route[i]) != 1) return 0;
    }
    vector<tuple<int, int, int>> raw(m);
    unordered_map<long long, int> length_of;
    length_of.reserve(m * 2 + 1);
    for (int i = 0; i < m; i++) {
        int u, v, l;
        if (scanf("%d %d %d", &u, &v, &l) != 3) return 0;
        raw[i] = make_tuple(u, v, l);
        long long key = (long long)min(u, v) * (n + 1) + max(u, v);
        if (length_of.find(key) == length_of.end()) length_of[key] = l;
    }
    unordered_map<long long, long long> block_start;
    block_start.reserve(g * 2 + 1);
    long long clock = 0;
    for (int i = 0; i + 1 < g; i++) {
        int u = route[i];
        int v = route[i + 1];
        long long key = (long long)min(u, v) * (n + 1) + max(u, v);
        auto it = length_of.find(key);
        int len = (it == length_of.end()) ? 0 : it->second;
        block_start[key] = clock;
        clock += len;
    }
    vector<vector<Edge>> adj(n + 1);
    for (int i = 0; i < m; i++) {
        int u = get<0>(raw[i]);
        int v = get<1>(raw[i]);
        int l = get<2>(raw[i]);
        long long key = (long long)min(u, v) * (n + 1) + max(u, v);
        long long bs = -1;
        auto it = block_start.find(key);
        if (it != block_start.end()) bs = it->second;
        adj[u].push_back(Edge{v, l, bs});
        adj[v].push_back(Edge{u, l, bs});
    }
    const long long INF = (1LL << 62);
    vector<long long> dist(n + 1, INF);
    typedef pair<long long, int> Item;
    priority_queue<Item, vector<Item>, greater<Item>> pq;
    dist[a] = k;
    pq.push(Item(k, a));
    while (!pq.empty()) {
        Item cur = pq.top();
        pq.pop();
        long long d = cur.first;
        int u = cur.second;
        if (d != dist[u]) continue;
        for (size_t i = 0; i < adj[u].size(); i++) {
            const Edge &e = adj[u][i];
            long long entry = d;
            if (e.block >= 0) {
                long long stop = e.block + e.len;
                if (entry >= e.block && entry < stop) entry = stop;
            }
            long long next = entry + e.len;
            if (next < dist[e.to]) {
                dist[e.to] = next;
                pq.push(Item(next, e.to));
            }
        }
    }
    printf("%lld\n", dist[b] - k);
    return 0;
}
