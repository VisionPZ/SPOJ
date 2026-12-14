## Problem

A rooted tree on `n` nodes with root `1`, each node carrying a distinct label `li` (`0 <= li <= 10^9`). A query `(x, k)` asks for the index of the node whose label is the `k`-th one in the subtree of `x`, where `k` never exceeds that subtree's size. There are up to `10^5` nodes and `10^4` queries.

The statement says "k-th largest", but the judge expects ascending order: in the sample, query `(2, 3)` over the subtree of `2` with labels `{3, 5, 7}` answers node `5`, whose label `7` is the maximum. The test data therefore uses the `k`-th smallest label, and the solution follows the data.

| item | bound |
|---|---|
| nodes `n` | `1 <= n <= 10^5` |
| labels | distinct, `0 <= li <= 10^9` |
| queries `m` | `1 <= m <= 10^4` |
| judge limit | 1 s, 1536 MB, 50000 B source |

## Idea

Flatten the tree with an Euler tour. A subtree of `x` becomes one contiguous range `[tin[x], tout[x])` of the tour, so each query is a range order-statistic query.

Build a persistent segment tree over label ranks: the root for position `p` counts the ranks of the first `p` tour entries. The multiset of a subtree is the difference `root[tout[x]] - root[tin[x]]`, and descending that difference by counts returns the `k`-th smallest rank in `O(log n)`. Since labels are distinct, each rank belongs to exactly one node, so a rank-to-node table finishes the answer.

The tour is iterative (`dfsStack`, `cursor`, `parent`) because a chain of `10^5` nodes would overflow recursion.

## Why It Works

1. In a depth-first tour, every node of the subtree of `x` is visited after `x` is entered and before `x` is exited, so the subtree is exactly the positions `[tin[x], tout[x])`.
2. `root[p]` stores the counts of the first `p` tour entries, hence the count difference of two roots is the label histogram of the range between them.
3. At every tree level the left child holds the smaller half of the ranks, so comparing `k` with the left count either keeps `k` (go left) or subtracts it (go right); after `log n` steps the surviving rank is the `k`-th smallest.
4. Labels are pairwise distinct, so rank `r` maps to a single node index in `nodeOfRank`.

## Code

**Iterative Euler tour.** `main` walks the flat adjacency arrays with an explicit stack and records `tin`/`tout`:

```cpp
    while (!dfsStack.empty()) {
        int u = dfsStack.back();
        int &edge = cursor[u];
        bool descended = false;
        while (edge != -1) {
            int v = to[edge];
            edge = nextEdge[edge];
            if (v == parent[u]) {
                continue;
            }
            parent[v] = u;
            tin[v] = static_cast<int>(order.size());
            order.push_back(v);
            dfsStack.push_back(v);
            descended = true;
            break;
        }
        if (!descended && edge == -1) {
            tout[u] = static_cast<int>(order.size());
            dfsStack.pop_back();
        }
    }
```

**Order statistic on a root difference.** `kthSmallest` descends two persistent roots at once:

```cpp
    int kthSmallest(int rightRoot, int leftRoot, int low, int high, int k) const {
        if (low == high) {
            return low;
        }
        int middle = (low + high) / 2;
        int leftCount = count[leftChild[rightRoot]] - count[leftChild[leftRoot]];
        if (k <= leftCount) {
            return kthSmallest(leftChild[rightRoot], leftChild[leftRoot], low, middle, k);
        }
        return kthSmallest(rightChild[rightRoot], rightChild[leftRoot], middle + 1, high,
                           k - leftCount);
    }
```

**Answering a query.** The subtree range selects the two roots, and the rank is resolved to a node:

```cpp
        int rank = tree.kthSmallest(root[tout[x]], root[tin[x]], 1, n, k);
        printf("%d\n", nodeOfRank[rank]);
```

## Complexity

| metric | cost |
|---|---|
| time | `O(n log n + m log n)` |
| space | `O(n log n)` |

The tour is linear; each of the `n` insertions and `m` queries touches one root-to-leaf path of height `O(log n)`. The persistent tree allocates about `n * (log2 n + 1)` nodes, roughly 1.8 million for `n = 10^5`.
