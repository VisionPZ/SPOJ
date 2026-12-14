# POLQUERY - Police Query (SPOJ)

<https://www.spoj.com/problems/POLQUERY/>

## Problem

A connected undirected graph has N cities and E roads. Two kinds of queries:

- type 1, `A B G1 G2`: are A and B still connected when the road G1-G2 is blocked?
- type 2, `A B C`: are A and B still connected when city C is removed?

Answers are `da` (yes) or `ne` (no).

| item | bound |
|---|---|
| N | 2 to 100000 |
| E | 1 to 500000 |
| Q | 1 to 100000 |

Sample:

```
13 15
1 2
2 3
3 5
2 4
4 6
2 6
1 4
1 7
7 8
7 9
7 10
8 11
8 12
9 12
12 13
5
1 5 13 1 2
1 6 2 1 4
1 13 6 7 8
2 13 6 7
2 13 6 8
```

Output:

```
da
da
da
ne
da
```

## Idea

Blocking one road only matters when that road is a bridge. Contract every 2-edge-connected component; the bridges form a tree, and A and B split exactly when the blocked bridge lies on their tree path.

Removing one city only matters when that city is an articulation point. Build the block-cut tree: one node per biconnected component and one per articulation point. A and B split exactly when C lies on the tree path between them.

Both trees are answered with preorder intervals and a binary-lifting LCA.

## Why It Works

1. A non-bridge lies on a cycle, so its removal leaves every endpoint pair connected; a bridge is the only edge whose removal can disconnect anything.
2. After contracting 2-edge-connected components, each remaining edge is a bridge, and the result of a connected graph is a tree, so two components are separated exactly when the blocked edge is on their unique path.
3. Two vertices stay connected after removing C exactly when C is not an articulation point, or when C is an articulation point outside the block-cut path between them.
4. The block-cut tree is a tree for a connected graph: every block is connected through its articulation points, and no cycle exists because a cycle of blocks would merge into one biconnected component.
5. In a tree, C lies on the path from X to Y exactly when `dist(X,C) + dist(C,Y) == dist(X,Y)`, which three LCA calls evaluate.

| term | meaning |
|---|---|
| `comp` | 2-edge-connected component id |
| `isArt` | articulation-point flag |
| `blockOf` | biconnected component of a non-articulation vertex |
| `artNode` | block-cut node of an articulation point |

## Code

```cpp
                if (p) {
                    if (low[v] < low[p]) low[p] = low[v];
                    if (low[v] > tin[p]) bridge[pe[v] >> 1] = 1;
                }
```

```cpp
                    if (low2[v] >= disc[p]) {
                        if (p != s || rootChildren > 1) isArt[p] = 1;
                        blockStart.push_back(static_cast<int>(blockVerts.size()));
                        while (true) {
                            int ee = estack.back();
                            estack.pop_back();
                            blockVerts.push_back(to[ee]);
                            blockVerts.push_back(to[ee ^ 1]);
                            if (ee == pe2[v]) break;
                        }
                    }
```

```cpp
            int c1 = comp[g1], c2 = comp[g2];
            if (bpar[c1] == c2) std::swap(c1, c2);
            bool inA = btin[c2] <= btin[comp[a]] && btin[comp[a]] <= btout[c2];
            bool inB = btin[c2] <= btin[comp[b]] && btin[comp[b]] <= btout[c2];
            std::puts(inA != inB ? "ne" : "da");
```

```cpp
            int x = isArt[a] ? artNode[a] : blockOf[a];
            int y = isArt[b] ? artNode[b] : blockOf[b];
            int z = artNode[c];
            int dxy = depth[x] + depth[y] - 2 * depth[lca(x, y)];
            int dxz = depth[x] + depth[z] - 2 * depth[lca(x, z)];
            int dzy = depth[z] + depth[y] - 2 * depth[lca(z, y)];
            std::puts(dxz + dzy == dxy ? "ne" : "da");
```

## Complexity

| phase | time | space |
|---|---|---|
| bridge search | O(N + E) | O(N + E) |
| 2-edge components | O(N + E) | O(N + E) |
| biconnected components | O(N + E) | O(N + E) |
| block-cut LCA table | O((N + E) log(N + E)) | O((N + E) log(N + E)) |
| one query | O(log(N + E)) | O(1) |
