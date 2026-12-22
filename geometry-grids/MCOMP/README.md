# MCOMP — Manhattan Companies (SPOJ)

<https://www.spoj.com/problems/MCOMP/>

## Problem

Each junction is a point with integer coordinates. A courier network is any set of links that lets every junction reach every other. The fewest links is N-1. Among all such networks, we want the one whose longest link is as short as possible. Print that shortest possible longest link, measured in Manhattan distance.

Input is one integer N on the first line, then N lines with two integers xi and yi. Output is one integer: the minimal maximum Manhattan distance over all spanning courier networks.

| Item | Bound |
|---|---|
| Junctions N | 2 to 100000 |
| Coordinates xi, yi | 0 to 100000 each |
| Judge limit | 1 s (page prints 1s-2s), 1536 MB, 50000 B source |

The answer fits in 32 bits; N drives the design.

The sample input:

```
3
0 0
0 2
2 0
```

The sample output:

```
2
```

## Idea

The aha moment: the fewest links form a tree, so we want the tree with the smallest worst link. That value is the largest edge of a minimum spanning tree (MST, the cheapest tree).

It is like paving roads between towns while keeping the single worst road as short as possible.

Building the MST of the complete graph is too slow, because N points give N(N-1)/2 pairs. For Manhattan distance, the MST is contained in the eight-octant nearest-neighbor graph. Each point keeps only its nearest neighbor per octant, so only O(N) candidate edges remain. Four axis transformations cover all eight octants, and each sweep costs O(N log N) with an ordered map. Kruskal then sorts those edges and joins components.

The takeaway: the bottleneck answer is the last edge Kruskal accepts.

## Why It Works

1. A connected network on N junctions needs at least N-1 links, and a tree has exactly N-1, so the minimum courier count is N-1.
2. Among all trees, the one with the smallest worst link is a minimum bottleneck spanning tree.
3. Every MST is a minimum bottleneck spanning tree. If an MST had a heavier worst edge than some tree, a cheaper exchange edge would lower its total weight.
4. For Manhattan distance, an MST lies inside the eight-octant nearest-neighbor graph. In each octant the nearest neighbor edge is enough.
5. In one octant, points are visited by increasing x+y. A point only needs the closest active point in the right y order, and dominated points are removed once.
6. The four sweeps swap or negate the axes, cover all eight octants, and emit O(N) candidate edges in total.
7. Kruskal joins candidate edges in increasing weight. The last accepted edge is the largest edge of the MST, and that is the answer.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `order` | point indices sorted by x+y |
| `active` | ordered map from -y to a point, the current octant window |
| `edges` | candidate edges with their Manhattan weight |
| `accepted` | edges Kruskal has joined so far |
| `answer` | weight of the last accepted edge |

The table names the quantities in the sweep and the join.

A script trace for the sample:

```
junctions: (0,0) (0,2) (2,0)
pairwise Manhattan distance:
  1-2: |0-0| + |0-2| = 2
  1-3: |0-2| + |0-0| = 2
  2-3: |0-2| + |2-0| = 4
Kruskal accepts 1-2 weight 2
Kruskal accepts 1-3 weight 2
largest accepted edge = 2
```

The largest accepted edge is 2, which matches the sample answer.

## Code

**Input scan.** One buffer holds the whole stream and a hand scanner returns integers.

```cpp
static int nextInt() {
    while (inputPos < inputLength &&
           (inputBuffer[inputPos] < '0' || inputBuffer[inputPos] > '9')) {
        inputPos++;
    }
    int value = 0;
    while (inputPos < inputLength &&
           inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        inputPos++;
    }
    return value;
}
```

The scanner skips any separator, so blank lines, tabs and CRLF all parse. It costs one pass over the input bytes.

**Octant sweep.** Sorted by x+y, the map holds the active points of one octant.

```cpp
        std::map<int, int> active;
        for (int index : order) {
            auto it = active.lower_bound(-points[index].y);
            while (it != active.end()) {
                int other = it->second;
                if (points[index].x - points[other].x <
                    points[index].y - points[other].y) {
                    break;
                }
                int dx = points[index].x - points[other].x;
                int dy = points[index].y - points[other].y;
                edges[edgeCount].weight = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);
                edges[edgeCount].from = index;
                edges[edgeCount].to = other;
                edgeCount++;
                it = active.erase(it);
            }
            active[-points[index].y] = index;
        }
```

`lower_bound(-y)` starts at the first point that can be dominated. Each point is erased once, so one sweep is O(N log N) in total.

**Kruskal.** Edges arrive sorted, so the last join carries the answer.

```cpp
    int answer = 0;
    int accepted = 0;
    for (int index = 0; index < edgeCount && accepted < pointCount - 1; index++) {
        if (joinComponents(edges[index].from, edges[index].to)) {
            answer = edges[index].weight;
            accepted++;
        }
    }
```

The loop stops after N-1 joins, when the tree is complete. The final weight assigned to `answer` is the largest edge of the MST.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Four sweeps | O(N log N) | O(N) |
| Edge sort | O(N log N) | O(N) |
| Kruskal | O(N α(N)) | O(N) |

Every phase is near linear or linearithmic in N, and the edge list stays at O(N).

| Measure | Big O |
|---|---|
| Time | O(N log N) |
| Space | O(N) |

The complete graph needs O(N^2) edges and time, so the octant sweep is what makes N = 100000 comfortable.
