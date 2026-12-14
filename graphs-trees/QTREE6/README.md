# QTREE6 - Query on a tree VI (SPOJ)

<https://www.spoj.com/problems/QTREE6/>

## Problem

A tree of N nodes starts with every node black. Two instruction forms follow: `0 u` asks how many nodes are connected to `u`, where two nodes are connected when every node on the path between them has the same color; `1 u` toggles the color of `u`.

| item | bound |
|---|---|
| nodes N | up to 100000 |
| instructions M | up to 100000 |
| colors | black or white, all black initially |

Sample input:

```
5
1 2
1 3
1 4
1 5
3
0 1
1 1
0 1
```

Sample output:

```
5
1
```

Second example:

```
7
1 2
1 3
2 4
2 5
3 6
3 7
4
0 1
1 1
0 2
0 3
```

Second output:

```
7
3
3
```

## Idea

Root the tree once; edges are never cut. For a node `u` and color `c`, let `S_c(u)` be the number of nodes `v` in the subtree of `u` whose path `u..v` is monochromatic of color `c`. Then `S_c(u) = [color(u)=c] * (1 + sum of S_c over children)`, and a query at `u` is `S_c(t)` for the highest ancestor `t` still monochromatic with `u`.

A link-cut tree holds the fixed tree and stores at each node, per color, an affine transform `T(s) = m*s + b` with `m = [color=c]` and `b = m*(1+virtualSum)`, where `virtualSum` sums the aggregate offsets of virtual children. Splay aggregates compose transforms along a preferred path, so applying the segment aggregate to 0 yields `S` at the top of the segment. `access` moves whole path segments between preferred and virtual edges, keeping `virtualSum` exact, and a toggle changes only one node's slope.

## Why It Works

1. Rooting the tree makes every path go through one child below each ancestor, so `S_c` of an ancestor depends on the path child plus virtual children only.
2. A segment of a preferred path acts as a composed transform: `S` at its top is the composition applied to `S` just below the segment, and the empty suffix below the path bottom is 0.
3. After `access(u)`, every child of `u` is a virtual child, so `virtualSum[u][c]` is the sum of `S_c` over the children of `u`, and `S_c(u) = 1 + virtualSum[u][c]` whenever `color(u)=c`.
4. When a path is detached during `access`, its aggregate offset is exactly `S_c` at its top node, which is the contribution of that virtual child; attaching subtracts the same quantity, so `virtualSum` stays correct.
5. A toggle flips one node's slope and offset; aggregates on the accessed path are recomputed upward by `pushUp`, and no child or edge is touched.
6. `findRunTop` finds the highest same-color ancestor from the per-splay color counts, so `S_c(top)` is exactly the size of the monochromatic component.

| term | meaning |
|---|---|
| `S_c(u)` | monochromatic downward region size at `u` for color `c` |
| `virtualSum` | sum of aggregate offsets of virtual children per color |
| `aggregateSlope` | composed slope `m` of a splay segment |
| `aggregateOffset` | composed offset `b` of a splay segment |

## Code

**Transform aggregate.** Each splay node composes the left segment, its own transform and the right segment.

```cpp
    int slopeTail = slopeNode & slopeRight;
    long long offsetTail = (slopeNode != 0 ? offsetRight : 0) + offsetNode;
    aggregateSlope[node][color] = slopeLeft & slopeTail;
    aggregateOffset[node][color] = (slopeLeft != 0 ? offsetTail : 0) + offsetLeft;
```

**Virtual subtrees.** Detaching a preferred child adds its top offset, attaching subtracts it.

```cpp
    for (int color = 0; color < 2; color++) {
      virtualSum[current][color] += aggregateOffset[right][color];
      virtualSum[current][color] -= aggregateOffset[last][color];
    }
```

**Query.** The run top is splayed, and its downward region is its own value plus the offset of the path below it.

```cpp
  return 1 + virtualSum[top][color] + aggregateOffset[childNode[top][1]][color];
```

**Toggle.** Only the accessed node changes color; every aggregate above it is recomputed.

```cpp
void toggleColor(int node) {
  accessNode(node);
  nodeColor[node] = !nodeColor[node];
  pushUp(node);
}
```

## Complexity

Each instruction performs one `access`, a constant number of splays and one run-top search.

| phase | time | space |
|---|---|---|
| build | O(N) | adjacency lists |
| access | amortized O(log N) | O(1) |
| query | amortized O(log N) | O(1) |
| toggle | amortized O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N) |

A breadth-first search per query would cost O(NM) in the worst case.
