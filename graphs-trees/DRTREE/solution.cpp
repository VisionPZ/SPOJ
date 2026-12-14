#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    vector<int> weight(n + 1);
    for (int i = 1; i <= n; ++i) {
        if (scanf("%d", &weight[i]) != 1) return 0;
    }
    vector<vector<int>> children(n + 1);
    vector<int> parent(n + 1, 1);
    for (int i = 2; i <= n; ++i) {
        int p;
        if (scanf("%d", &p) != 1) return 0;
        parent[i] = p;
        children[p].push_back(i);
    }
    vector<int> tin(n + 1, 0), depth(n + 1, 0), order;
    order.reserve(n);
    vector<int> stack;
    stack.push_back(1);
    while (!stack.empty()) {
        int v = stack.back();
        stack.pop_back();
        tin[v] = static_cast<int>(order.size());
        order.push_back(v);
        for (int c : children[v]) {
            depth[c] = depth[v] + 1;
            stack.push_back(c);
        }
    }
    vector<long long> prefix(n + 1, 0);
    for (int i = 0; i < n; ++i) {
        prefix[i + 1] = prefix[i] + weight[order[i]];
    }
    vector<int> size(n + 1, 1);
    for (int i = n - 1; i >= 0; --i) {
        int v = order[i];
        for (int c : children[v]) size[v] += size[c];
    }
    int log = 1;
    while ((1 << log) <= n) ++log;
    vector<vector<int>> up(log, vector<int>(n + 1, 1));
    for (int v = 1; v <= n; ++v) up[0][v] = parent[v];
    for (int k = 1; k < log; ++k) {
        for (int v = 1; v <= n; ++v) {
            up[k][v] = up[k - 1][up[k - 1][v]];
        }
    }
    int q;
    if (scanf("%d", &q) != 1) return 0;
    int root = 1;
    long long total = prefix[n];
    for (int i = 0; i < q; ++i) {
        char op;
        int a;
        if (scanf(" %c %d", &op, &a) != 2) return 0;
        if (op == 'R') {
            root = a;
            continue;
        }
        if (a == root) {
            printf("%lld\n", total);
            continue;
        }
        bool ancestor = tin[a] <= tin[root] && tin[root] < tin[a] + size[a];
        if (!ancestor) {
            printf("%lld\n", prefix[tin[a] + size[a]] - prefix[tin[a]]);
            continue;
        }
        int steps = depth[root] - depth[a] - 1;
        int child = root;
        for (int k = 0; k < log; ++k) {
            if (steps & (1 << k)) child = up[k][child];
        }
        printf("%lld\n", total - (prefix[tin[child] + size[child]] - prefix[tin[child]]));
    }
    return 0;
}
