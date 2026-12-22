# ELC — Electrification (SPOJ)

<https://www.spoj.com/problems/ELC/>

## Problem

Each city lists house positions on a flat plane. Connect every house using cables and optional splitter boxes (transformers) so total cable length stays as small as possible.

The input starts with `t`, the number of cities. Each city gives `N`, followed by `N` coordinate pairs `(x, y)`.

For each city, print `M` (`0 <= M <= N`), then `M` transformer coordinates. Next print `K` (`N + M - 1 <= K <= (M + N) * (M + N - 1) / 2`). Then print `K` index pairs linking houses `0..N-1` and transformers `N..N+M-1`.

The judge scores `total_score = (200 + time) * (score_1 + ... + score_t) / 200`, where `score_i` is the cable length of city `i` and `time` is runtime in seconds.

The table below lists the problem constraints and judge limits.

| Item | Bound |
|---|---|
| Cities `t` | `t <= 50` |
| Houses `N` | `3 <= N <= 3000` |
| Coordinates | `0.0 <= x, y <= 10000.0` |
| Judge limit | `2000 ms`, `60000 B` source |

Total point count reaches `150000`, so fast geometry and short runtime both matter for the score.

The sample input:

```
1
4
1.0 1.0
1.0 11.0
11.0 1.0
11.0 11.0
```

The statement sample output (length `28.284271`):

```
1
6.0 6.0
4
0 4
1 4
2 4
4 3
```

## Idea

Imagine stretching rubber bands between pins and snapping small rings into triangles and four-pin frames before sliding every ring tight. We compute a Delaunay triangulation (a planar mesh of non-overlapping empty-circle triangles) with divide-and-conquer and exact predicates.

We build the exact Euclidean Minimum Spanning Tree (EMST) from those mesh edges and record its Kruskal reconstruction tree (a binary merge tree) with constant-time lowest common ancestor queries. Each triangle gives a 1-splitter candidate via `fermatPoint`, and each convex two-triangle quad gives a 2-splitter candidate via `melzak4Steiner`.

Greedy packing selects disjoint cut-edge candidates in priority order, keeping the graph a valid tree at every step. Local splits, Smith linear solves over full splitter trees, and four-point flips refine the layout, followed by a second pass over blocked candidates.

## Why It Works

Each transformation keeps the network connected and reduces total cable length.

1. Duplicate houses collapse into one representative and reconnect later with zero-length edges.
2. Collinear point sets return the sorted chain with zero splitters.
3. Sorting the `k` terminals of a candidate by Euler entry time yields the exact `k - 1` tree edges cut by consecutive lowest common ancestors.
4. Replacing pairwise-disjoint cut edge sets with connected Steiner components keeps every merge subtree connected by bottom-up induction on the merge tree.
5. In a strictly convex quad, only the two non-crossing pairings can form a minimal 2-splitter tree.

The table below maps the key helpers to their roles.

| Symbol | Role |
|---|---|
| `buildDelaunay` | divide-and-conquer quad-edge Delaunay mesh with exact `orient2d` and `incircle` |
| `KruskalTree` | merge tree over sorted edges with packed sparse-table `lowestCommonAncestor` |
| `melzak4Steiner` | closed-form two-splitter Simpson line construction without square roots |
| `smithRelaxAndCollapse` | simultaneous linear solve over each connected splitter component |

Every accepted step preserves a spanning tree on the unique houses plus surviving splitters.

On the sample `10 x 10` square, the solver produces two splitters:

```
2
6.0 3.886751
6.0 8.113249
5
0 4
1 5
2 4
3 5
4 5
```

This layout reaches length `27.320508`, matching `10 * (1 + sqrt(3))` and cutting `8.93%` off the `30.0` spanning tree.

## Code

**Closed-form 4-point Melzak construction.** Computes outward equilateral apices and finds both splitter positions along the Simpson segment with no square roots.

```cpp
static inline bool melzak4Steiner(double ax, double ay, double bx, double by,
                                  double cx, double cy, double dx, double dy,
                                  double maxLen2, double &s1x, double &s1y,
                                  double &s2x, double &s2y, double &len2Out) {
  double apex1x, apex1y, apex2x, apex2y;
  outwardEquilateralApex(ax, ay, bx, by, 0.5 * (cx + dx), 0.5 * (cy + dy), apex1x, apex1y);
  outwardEquilateralApex(cx, cy, dx, dy, 0.5 * (ax + bx), 0.5 * (ay + by), apex2x, apex2y);
  double spanX = apex2x - apex1x, spanY = apex2y - apex1y;
  double spanLen2 = spanX * spanX + spanY * spanY;
  if (spanLen2 <= 1e-20 || spanLen2 >= maxLen2) return false;
  double center1x = (ax + bx + apex1x) * (1.0 / 3.0), center1y = (ay + by + apex1y) * (1.0 / 3.0);
  double center2x = (cx + dx + apex2x) * (1.0 / 3.0), center2y = (cy + dy + apex2y) * (1.0 / 3.0);
  double invSpan2 = 2.0 / spanLen2;
  double param1 = ((center1x - apex1x) * spanX + (center1y - apex1y) * spanY) * invSpan2;
  if (!(param1 > 1e-6 && param1 < 1.0 - 1e-6)) return false;
  double param2 = 1.0 - ((center2x - apex2x) * (-spanX) + (center2y - apex2y) * (-spanY)) * invSpan2;
  if (!(param2 > param1 + 1e-6 && param2 < 1.0 - 1e-6)) return false;
  s1x = apex1x + param1 * spanX;
  s1y = apex1y + param1 * spanY;
  s2x = apex1x + param2 * spanX;
  s2y = apex1y + param2 * spanY;
  double abx = bx - ax, aby = by - ay, cdx = dx - cx, cdy = dy - cy;
  if ((abx * (s1y - ay) - aby * (s1x - ax)) * (abx * (apex1y - ay) - aby * (apex1x - ax)) >= 0.0) return false;
  if ((cdx * (s2y - cy) - cdy * (s2x - cx)) * (cdx * (apex2y - cy) - cdy * (apex2x - cx)) >= 0.0) return false;
  len2Out = spanLen2;
  return true;
}
```

Rejecting `spanLen2 >= maxLen2` and out-of-range parameters avoids square roots on losing pairings. The final sign checks confirm each splitter sits on the interior side of its pair.

**Scale-invariant candidate priority.** Balances relative angle savings against absolute length reduction without calling power or root functions.

```cpp
static inline double fstPriority(double saving, double length) {
  double ratio = saving / (length + 1e-12);
  return ratio * ratio * ratio * saving;
}
```

The value matches `saving^4 / length^3` up to the small guard against zero length. Dense equilateral frames outrank wide skinny triples, while huge savings still beat tiny corners.

**Disjoint merge-tree cut check.** Evaluates the exact cut edges and length gain of a 3-point or 4-point candidate in constant time.

```cpp
static double evaluateKrtCut(FstCandidate &cand, bool useMap) {
  if (cand.size == 3) {
    int p0 = useMap ? aliveToCompact[cand.terminals[0]] : cand.terminals[0];
    int p1 = useMap ? aliveToCompact[cand.terminals[1]] : cand.terminals[1];
    int p2 = useMap ? aliveToCompact[cand.terminals[2]] : cand.terminals[2];
    sortThreeByEntry(p0, p1, p2);
    cand.krtEdges[0] = krt.lowestCommonAncestor(p0, p1);
    cand.krtEdges[1] = krt.lowestCommonAncestor(p1, p2);
    return krt.edgeLen[cand.krtEdges[0]] + krt.edgeLen[cand.krtEdges[1]] - cand.steinerLen;
  }
  int p0 = useMap ? aliveToCompact[cand.terminals[0]] : cand.terminals[0];
  int p1 = useMap ? aliveToCompact[cand.terminals[1]] : cand.terminals[1];
  int p2 = useMap ? aliveToCompact[cand.terminals[2]] : cand.terminals[2];
  int p3 = useMap ? aliveToCompact[cand.terminals[3]] : cand.terminals[3];
  sortFourByEntry(p0, p1, p2, p3);
  cand.krtEdges[0] = krt.lowestCommonAncestor(p0, p1);
  cand.krtEdges[1] = krt.lowestCommonAncestor(p1, p2);
  cand.krtEdges[2] = krt.lowestCommonAncestor(p2, p3);
  return krt.edgeLen[cand.krtEdges[0]] + krt.edgeLen[cand.krtEdges[1]] + krt.edgeLen[cand.krtEdges[2]] - cand.steinerLen;
}
```

Consecutive merge-tree ancestors in Euler entry order are always distinct edges whose removal splits the terminals into separate components. The exact same helper rescores blocked candidates on the updated tree in round two.

## Complexity

The phase costs for one city with `N` unique houses follow below.

| Phase | Time | Space |
|---|---|---|
| Bulk read and dedup | `O(N log N)` | `O(N)` |
| Delaunay mesh | `O(N log N)` | `O(N)` |
| Radix sort and `KruskalTree` | `O(N log N)` | `O(N log N)` |
| Candidate generation and packing | `O(N log N)` | `O(N)` |
| Splits, Smith solves, flips, round two | `O(N log N)` | `O(N log N)` |
| Buffered output | `O(N)` | `O(1)` block |

Static arrays reuse all storage across cities with zero per-node heap allocations.

The overall asymptotic bounds across `t` cities follow below.

| Measure | Big O |
|---|---|
| Time | `O(t * N log N)` |
| Space | `O(N log N)` |

Naive Prim takes `O(t * N^2)` time, while this pipeline computes a stronger planar Steiner network in near-linearithmic time per city.
