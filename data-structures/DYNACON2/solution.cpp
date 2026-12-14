#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

struct RollbackDSU {
    std::vector<int> parent;
    std::vector<int> size;
    std::vector<int> changed;
    std::vector<int> root;
    std::vector<int> rootSize;

    explicit RollbackDSU(int n) : parent(static_cast<std::size_t>(n) + 1),
                                  size(static_cast<std::size_t>(n) + 1, 1) {
        for (int i = 1; i <= n; ++i) parent[static_cast<std::size_t>(i)] = i;
    }

    int find(int x) const {
        while (parent[static_cast<std::size_t>(x)] != x) {
            x = parent[static_cast<std::size_t>(x)];
        }
        return x;
    }

    void unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return;
        if (size[static_cast<std::size_t>(a)] < size[static_cast<std::size_t>(b)]) {
            std::swap(a, b);
        }
        changed.push_back(b);
        root.push_back(a);
        rootSize.push_back(size[static_cast<std::size_t>(a)]);
        parent[static_cast<std::size_t>(b)] = a;
        size[static_cast<std::size_t>(a)] += size[static_cast<std::size_t>(b)];
    }

    std::size_t snapshot() const { return changed.size(); }

    void rollback(std::size_t mark) {
        while (changed.size() > mark) {
            int b = changed.back();
            int a = root.back();
            parent[static_cast<std::size_t>(b)] = b;
            size[static_cast<std::size_t>(a)] = rootSize.back();
            changed.pop_back();
            root.pop_back();
            rootSize.pop_back();
        }
    }
};

struct SegmentTree {
    int length;
    std::vector<std::vector<std::pair<int, int>>> bucket;

    explicit SegmentTree(int m) : length(m),
                                  bucket(static_cast<std::size_t>(4) *
                                             static_cast<std::size_t>(std::max(m, 1))) {}

    void insert(int ql, int qr, int a, int b) {
        insert(1, 0, length, ql, qr, a, b);
    }

    void insert(int node, int l, int r, int ql, int qr, int a, int b) {
        if (qr <= l || r <= ql) return;
        if (ql <= l && r <= qr) {
            bucket[static_cast<std::size_t>(node)].push_back({a, b});
            return;
        }
        int mid = l + (r - l) / 2;
        insert(node * 2, l, mid, ql, qr, a, b);
        insert(node * 2 + 1, mid, r, ql, qr, a, b);
    }
};

void solve(int node, int l, int r, SegmentTree& tree, RollbackDSU& dsu,
           const std::vector<int>& kind, const std::vector<int>& first,
           const std::vector<int>& second, std::string& output) {
    std::size_t mark = dsu.snapshot();
    for (const std::pair<int, int>& edge : tree.bucket[static_cast<std::size_t>(node)]) {
        dsu.unite(edge.first, edge.second);
    }
    if (r - l == 1) {
        if (kind[static_cast<std::size_t>(l)] == 2) {
            int a = first[static_cast<std::size_t>(l)];
            int b = second[static_cast<std::size_t>(l)];
            output += dsu.find(a) == dsu.find(b) ? "YES\n" : "NO\n";
        }
    } else {
        int mid = l + (r - l) / 2;
        solve(node * 2, l, mid, tree, dsu, kind, first, second, output);
        solve(node * 2 + 1, mid, r, tree, dsu, kind, first, second, output);
    }
    dsu.rollback(mark);
}

}

int main() {
    int n = 0;
    int m = 0;
    std::string output;
    while (std::scanf("%d %d", &n, &m) == 2) {
        if (n <= 0 || m < 0) return 0;
        std::vector<int> kind(static_cast<std::size_t>(std::max(m, 1)));
        std::vector<int> first(static_cast<std::size_t>(std::max(m, 1)));
        std::vector<int> second(static_cast<std::size_t>(std::max(m, 1)));
        std::unordered_map<std::uint64_t, int> open;
        open.reserve(static_cast<std::size_t>(m) * 2 + 1);
        SegmentTree tree(std::max(m, 1));
        const std::uint64_t base = static_cast<std::uint64_t>(n) + 1;
        for (int t = 0; t < m; ++t) {
            char operation[8];
            int a = 0;
            int b = 0;
            if (std::scanf("%7s %d %d", operation, &a, &b) != 3) return 0;
            kind[static_cast<std::size_t>(t)] = operation[0] == 'a' ? 0
                                               : operation[0] == 'r' ? 1
                                                                    : 2;
            first[static_cast<std::size_t>(t)] = a;
            second[static_cast<std::size_t>(t)] = b;
            std::uint64_t key = static_cast<std::uint64_t>(std::min(a, b)) * base +
                                static_cast<std::uint64_t>(std::max(a, b));
            if (operation[0] == 'a') {
                open[key] = t;
            } else if (operation[0] == 'r') {
                auto it = open.find(key);
                if (it == open.end()) return 0;
                tree.insert(it->second, t, std::min(a, b), std::max(a, b));
                open.erase(it);
            }
        }
        for (const auto& entry : open) {
            int a = static_cast<int>(entry.first / base);
            int b = static_cast<int>(entry.first % base);
            tree.insert(entry.second, m, a, b);
        }
        RollbackDSU dsu(n);
        solve(1, 0, tree.length, tree, dsu, kind, first, second, output);
    }
    std::fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
