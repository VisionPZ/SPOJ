# QTREE7 - Query on a tree VII (SPOJ)

<https://www.spoj.com/problems/QTREE7/>

## Problem

A tree of N nodes; every node has a color (0 or 1) and an integer weight. Three instructions follow: `0 u` asks for the maximum weight among the nodes connected to `u`, where two nodes are connected when every node on the path between them has the same color; `1 u` toggles the color of `u`; `2 u w` sets the weight of `u` to `w`.

| item | bound |
|---|---|
| nodes N | up to 100000 |
| instructions M | up to 100000 |
| weights | `-10^9 .. 10^9` |

Sample input:

```
5
1 2
1 3
1 4
1 5
0 1 1 1 1
1 2 3 4 5
3
0 1
1 1
0 1
```

Sample output:

```
1
5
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
0 0 0 0 0 0 0
1 2 3 4 5 6 7
4
0 1
1 1
0 2
0 3
```

Second output:

```
7
5
7
```

## Idea

Root the tree once; edges never change. For a node `u` and color `c`, let `D_c(u)` be the maximum weight reachable going only downward from `u` through color-`c` nodes. Then `D_c(u) = max(weight(u), max over children v of color c of D_c(v))` when `color(u) = c`, and the answer at `u` is `D_c(t)` for the highest ancestor `t` of `u` that is still color `c` and connected to `u`.

A link-cut tree holds the fixed tree. Each node keeps, per color, a max-heap of `D_c` of its virtual children (lazy deletion removes detached ones), and each splay node aggregates three values per color over its preferred-path segment: whether the whole segment is color `c` (`uniform`), the maximum of the color-`c` prefix run (`prefixMax`) and the maximum of the color-`c` suffix run (`suffixMax`). `access(u)` moves path segments between preferred and virtual edges, transferring their `prefixMax` into or out of the heaps, so the stored heap entries always equal the current downward component maxima. After `access(u)`, `u` is the rightmost node of its splay tree, and `suffixMax[u][color(u)]` is exactly the maximum of its monochromatic component.

## Why It Works

1. Rooting the tree makes every path go through one child below each ancestor, so the downward region `D_c` of a node depends only on its path child and its virtual children.
2. `prefixMax`/`suffixMax` compose like run aggregates: a prefix stays inside the left segment unless the left segment is entirely color `c`, in which case it continues through the node and into the right segment; the suffix is symmetric.
3. `D_c` of a virtual child is invariant under any restructuring inside its splay tree, because preferred-path changes never alter the represented tree; detaching stores it and attaching removes the same value, so the heaps stay exact.
4. After `access(u)`, the splay tree is exactly the root-to-`u` path with `u` rightmost, so its color-`c` suffix run is the maximal monochromatic run containing `u`, and every off-path branch of that run is a virtual child already folded into the aggregate.
5. A toggle or weight change accesses the node first, so the node is a splay root; flipping its color or weight and recomputing it updates every aggregate that can depend on it.

| term | meaning |
|---|---|
| `D_c(u)` | maximum weight in the downward color-`c` region of `u` |
| `uniformColor` | whether every node of a splay segment has color `c` |
| `prefixMax`, `suffixMax` | maximum over the color-`c` prefix/suffix run of a segment |
| `virtualMax` | maximum `D_c` over the virtual children of a node |

## Code

**Splay aggregate.** For each color the segment is uniform only if both children and the node are that color; prefix and suffix runs continue across the node only when it matches.

```cpp
    uniformColor[node][side] = same && leftUniform && rightUniform;
    long long own = same ? std::max(nodeWeight[node], virtualMax[node][side])
                         : NEGATIVE_INFINITY;
    long long leftPrefix = prefixMax[left][side];
    long long rightPrefix = prefixMax[right][side];
    long long leftSuffix = suffixMax[left][side];
    long long rightSuffix = suffixMax[right][side];
    if (left != 0 && !leftUniform) {
      prefixMax[node][side] = leftPrefix;
    } else if (same) {
      prefixMax[node][side] = std::max(std::max(leftPrefix, own), rightPrefix);
    } else {
      prefixMax[node][side] = leftPrefix;
    }
    if (right != 0 && !rightUniform) {
      suffixMax[node][side] = rightSuffix;
    } else if (same) {
      suffixMax[node][side] = std::max(std::max(rightSuffix, own), leftSuffix);
    } else {
      suffixMax[node][side] = rightSuffix;
    }
```

**Virtual children.** Detaching a preferred child pushes its downward maximum, attaching pops the same value through lazy deletion.

```cpp
      if (right != 0 && prefixMax[right][side] > NEGATIVE_INFINITY) {
        heapPush(current, side, static_cast<int>(prefixMax[right][side]));
      }
      if (last != 0 && prefixMax[last][side] > NEGATIVE_INFINITY) {
        heapErase(current, side, static_cast<int>(prefixMax[last][side]));
      }
```

**Query.** After the access the answer is the suffix run maximum in the node's own color.

```cpp
long long queryComponent(int node) {
  accessNode(node);
  return suffixMax[node][nodeColor[node]];
}
```

**Toggle.** Access first, then change the node and recompute it as the splay root.

```cpp
void toggleColor(int node) {
  accessNode(node);
  nodeColor[node] ^= 1;
  pushUp(node);
}
```

## Complexity

Each instruction is one `access`: amortized O(log N) splay work plus O(log N) heap operations per preferred-path change, each heap operation O(log N).

| phase | time | space |
|---|---|---|
| build | O(N log N) | adjacency lists and heaps |
| access | amortized O(log^2 N) | O(1) |
| query | amortized O(log^2 N) | O(1) |
| toggle / weight change | amortized O(log^2 N) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + M) log^2 N) |
| space | O(N) |

A breadth-first search per query would cost O(NM) in the worst case.
