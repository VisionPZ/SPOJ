# DYNACON2 - Dynamic Connectivity 2 (SPOJ)

<https://www.spoj.com/problems/DYNACON2/>

## Problem

A graph on N vertices (N <= 100000) starts with no edges. M queries (M <= 100000) follow:

| query | meaning | guarantee |
|---|---|---|
| `add A B` | insert edge A-B | no edge A-B exists at that moment |
| `rem A B` | delete edge A-B | edge A-B exists |
| `conn A B` | print YES if a path joins A and B, else NO | A and B differ |

The statement sample is the first judge case.

## Idea

All M queries are read before anything is answered, so the problem becomes offline dynamic connectivity. An edge A-B stays alive during a half-open interval of query times `[t_add, t_rem)`; each interval is inserted into a segment tree over time, covering O(log M) nodes. A DFS over that tree carries a union-by-size DSU with no path compression: entering a node unions every edge stored there, a leaf answers the `conn` query at that time, and leaving the node rolls the DSU back to the snapshot taken on entry. The answers come out in leaf order, which is query order.

## Why It Works

1. An edge interval is stored exactly in the nodes whose ranges it fully covers, so at leaf t the DSU holds exactly the edges alive at time t, and a `conn` answer is the DSU verdict.
2. Union by size bounds the depth of every DSU tree by O(log N); each union changes one parent pointer and one size, and both old values are pushed on a stack.
3. Rollback pops that stack down to the saved snapshot, restoring every parent and size exactly, so sibling subtrees start from the same clean state.
4. Edges still open after the last query get the interval `[t_add, M)`, and an edge added at t and removed at t' is inactive outside `(t, t')`, which matches the query semantics.

## Code

```cpp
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
```

```cpp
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
```

```cpp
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
```

## Complexity

| phase | time | space |
|---|---|---|
| one edge interval insert | O(log M) | O(log M) node entries |
| DFS with rollback DSU | O(M log M log N) | O(N + M log M) |
| whole input | O(M log M log N) | O(N + M log M) |
