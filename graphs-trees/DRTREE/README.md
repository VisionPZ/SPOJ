# DRTREE - Rooted tree (SPOJ)

<https://www.spoj.com/problems/DRTREE/>

## Problem

A tree of N nodes is rooted at node 1 and every node carries a weight. Two operations are interleaved: `S a` asks for the sum of weights in the subtree of `a`, `R a` moves the root to `a`. The subtree is always taken with respect to the current root.

| item | bound |
|---|---|
| N | up to 100000 |
| weight | up to 10^9 |
| Q | up to 100000 |

Sample:

```
5
2 1 1 1 2
1 1 2 2
3
S 2
R 2
S 1
```

Output:

```
4
3
```

## Idea

Fix the tree once at root 1 and give every node an Euler interval `[tin, tin+size)`. Subtree sums of the fixed rooting become prefix sums over the Euler order. For a query `S a` with current root `r`:

1. `a == r`: the answer is the whole tree.
2. `a` is not an ancestor of `r` in the fixed rooting: the answer is the fixed subtree sum of `a`.
3. `a` is an ancestor of `r`: the subtree of `a` under root `r` is everything except the fixed subtree of the child `c` of `a` that lies on the path to `r`.

The child `c` is found by lifting `r` up `depth[r] - depth[a] - 1` edges with binary lifting.

## Why It Works

1. Rerooting only changes the parent direction along the path from `r` to `a`; all other edges keep their orientation.
2. If `a` is not on that path, its descendants are exactly its fixed-root descendants.
3. If `a` lies on the path and `a != r`, the only part cut off from `a` is the fixed subtree of the next node `c` toward `r`, so the answer is `total - sum(c)`.
4. If `a == r`, no edge is cut and the answer is `total`.
5. `c` is the ancestor of `r` at depth `depth[a] + 1`, reached exactly by binary lifting.

| term | meaning |
|---|---|
| `tin`, `size` | Euler position and subtree size in the fixed rooting |
| `prefix` | prefix sums of weights over the Euler order |
| `up[k][v]` | 2^k-th ancestor of `v` |

## Code

```cpp
        tin[v] = static_cast<int>(order.size());
        order.push_back(v);
```

```cpp
        bool ancestor = tin[a] <= tin[root] && tin[root] < tin[a] + size[a];
        if (!ancestor) {
            printf("%lld\n", prefix[tin[a] + size[a]] - prefix[tin[a]]);
            continue;
        }
```

```cpp
        int steps = depth[root] - depth[a] - 1;
        int child = root;
        for (int k = 0; k < log; ++k) {
            if (steps & (1 << k)) child = up[k][child];
        }
        printf("%lld\n", total - (prefix[tin[child] + size[child]] - prefix[tin[child]]));
```

## Complexity

| phase | time | space |
|---|---|---|
| preprocessing | O(N log N) | O(N log N) |
| each `R` | O(1) | O(1) |
| each `S` | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + Q) log N) |
| space | O(N log N) |
