# GRASSPLA - Grass Planting (SPOJ)

<https://www.spoj.com/problems/GRASSPLA/>

## Problem

A tree of N pastures is connected by N-1 roads. A sequence of M steps follows: `P a b` plants one patch of grass on every road of the path from a to b, and `Q a b` asks how many patches of grass lie on the road between a and b. Every query prints its answer on its own line, in input order.

| item | bound |
|---|---|
| pastures `N` | 2 to 100000 |
| steps `M` | 1 to 100000 |
| endpoints `a`, `b` | 1 to N |
| judge limit | 1000 ms, 1536 MB, source 50000 B |

Sample input:

```
4 6
1 4
2 4
3 4
P 2 3
P 1 3
Q 3 4
P 1 4
Q 2 4
Q 1 4
```

Sample output:

```
2
1
2
```

## Idea

Root the tree at pasture 1. A path add `a-b` touches an edge exactly when the edge separates a from b. Instead of writing on every edge of the path, write a signed count on vertices: +1 at a, +1 at b, and -2 at the lowest common ancestor of a and b. The number of patches on the edge above a vertex v is then the sum of those signed counts over the whole subtree of v.

An Euler tour turns each subtree into one contiguous interval, so a Fenwick tree over entry times answers both point updates and subtree sums in O(log N). Binary lifting finds the lowest common ancestor in O(log N).

A query names a road by its two endpoints. One endpoint is the parent of the other, so the deeper endpoint is the child, and its subtree sum is the number of patches on that road.

## Why It Works

1. Fix an edge and let `c` be its child endpoint. A path crosses that edge exactly when one of its endpoints lies in the subtree of `c` and the other does not.
2. For one path, the signed sum over the subtree of `c` is 1 when exactly one endpoint is inside: only that endpoint contributes +1.
3. When both endpoints are inside, so is their lowest common ancestor, and the sum is 1 + 1 - 2 = 0. When neither is inside, the sum is 0.
4. Summing over all paths, the subtree sum at `c` counts exactly the paths that cross the edge, which is the number of patches on it.
5. The Euler interval `[tin[v], tout[v]]` is exactly the subtree of `v`, so `prefix(tout[v]) - prefix(tin[v] - 1)` is that subtree sum.

## Code

**Signed counters over the Euler tour.** A Fenwick tree holds the vertex weights.

```cpp
struct Fenwick {
  int size;
  std::vector<int> tree;
  explicit Fenwick(int n) : size(n), tree(static_cast<size_t>(n) + 1, 0) {}
  void add(int index, int delta) {
    for (; index <= size; index += index & -index) tree[index] += delta;
  }
  int prefix(int index) const {
    int sum = 0;
    for (; index > 0; index -= index & -index) sum += tree[index];
    return sum;
  }
};
```

**Path add.** Equalize depths with the jump table, find the lowest common ancestor, then write +1, +1 and -2.

```cpp
        int x = a;
        int y = b;
        if (depth[x] < depth[y]) std::swap(x, y);
        int difference = depth[x] - depth[y];
        for (int k = 0; k < levels; k++)
          if ((difference >> k) & 1) x = jump[k][x];
        int common = x;
        if (x != y) {
          for (int k = levels - 1; k >= 0; k--) {
            if (jump[k][x] != jump[k][y]) {
              x = jump[k][x];
              y = jump[k][y];
            }
          }
          common = parent[x];
        }
        fenwick.add(tin[a], 1);
        fenwick.add(tin[b], 1);
        fenwick.add(tin[common], -2);
```

**Road query.** The deeper endpoint is the child, and two prefix sums give its subtree total.

```cpp
        int child = depth[a] >= depth[b] ? a : b;
        std::printf("%d\n", fenwick.prefix(tout[child]) - fenwick.prefix(tin[child] - 1));
```

## Complexity

| phase | time | space |
|---|---|---|
| Euler tour and jump table | O(N log N) | O(N log N) |
| one `P` | O(log N) | none |
| one `Q` | O(log N) | none |
| whole input | O((N + M) log N) | O(N log N) |

A path walk would cost O(N) per step, so on a 100000-node chain it needs a hundred thousand steps where the jump table needs seventeen.
