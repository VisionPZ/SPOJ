#include <cstdio>
#include <vector>

int main() {
    int tests;
    if (scanf("%d", &tests) != 1) {
        return 0;
    }
    for (int tc = 1; tc <= tests; ++tc) {
        int n;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        std::vector<int> parent(static_cast<size_t>(n) + 1, 0);
        std::vector<std::vector<int>> children(static_cast<size_t>(n) + 1);
        for (int node = 1; node <= n; ++node) {
            int m;
            if (scanf("%d", &m) != 1) {
                return 0;
            }
            for (int j = 0; j < m; ++j) {
                int child;
                if (scanf("%d", &child) != 1) {
                    return 0;
                }
                parent[static_cast<size_t>(child)] = node;
                children[static_cast<size_t>(node)].push_back(child);
            }
        }
        int root = 1;
        while (root <= n && parent[static_cast<size_t>(root)] != 0) {
            ++root;
        }
        std::vector<int> depth(static_cast<size_t>(n) + 1, 0);
        std::vector<int> stack;
        if (root <= n) {
            stack.push_back(root);
        }
        while (!stack.empty()) {
            int node = stack.back();
            stack.pop_back();
            for (int child : children[static_cast<size_t>(node)]) {
                depth[static_cast<size_t>(child)] = depth[static_cast<size_t>(node)] + 1;
                stack.push_back(child);
            }
        }
        int q;
        if (scanf("%d", &q) != 1) {
            return 0;
        }
        printf("Case %d:\n", tc);
        while (q-- > 0) {
            int v;
            int w;
            if (scanf("%d %d", &v, &w) != 2) {
                return 0;
            }
            while (depth[static_cast<size_t>(v)] > depth[static_cast<size_t>(w)]) {
                v = parent[static_cast<size_t>(v)];
            }
            while (depth[static_cast<size_t>(w)] > depth[static_cast<size_t>(v)]) {
                w = parent[static_cast<size_t>(w)];
            }
            while (v != w) {
                v = parent[static_cast<size_t>(v)];
                w = parent[static_cast<size_t>(w)];
            }
            printf("%d\n", v);
        }
    }
    return 0;
}
