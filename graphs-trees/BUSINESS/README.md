# BUSINESS - Mining your own business (SPOJ)

<https://www.spoj.com/problems/BUSINESS/>

## Problem

A connected mine of tunnels and junctions must get escape shafts so that after any single junction collapses, every surviving worker can still reach a shaft. Output the minimum number of shafts and the number of ways to place that minimum.

| item | bound |
|---|---|
| tunnels N per case | up to 50000 |
| junctions | up to N+1, numbered from 1 |
| answer | fits in a signed 64-bit integer |

Sample:

```
9
1 3
4 1
3 5
1 2
2 6
1 5
6 3
1 6
3 2
6
1 2
1 3
2 4
2 5
3 6
3 7
0
```

Output:

```
Case 1: 2 4
Case 2: 4 1
```

## Idea

Split the graph into biconnected components (blocks) and mark the articulation points. Every block is a leaf or an inner node of the block-cut tree. A block with no articulation point is the whole graph, so two shafts are needed there, placed on any two of its vertices. A block with exactly one articulation point needs one shaft on any of its other vertices. A block with two or more articulation points needs none, because its neighbors already guard it.

## Why It Works

1. A junction collapses, so every block containing it loses exactly that junction; the remaining blocks stay connected through their other articulation points.
2. If a block has one articulation point, the only way to protect the workers of that block from the collapse of that articulation point is a shaft inside the block; any non-articulation vertex works, giving `size-1` choices.
3. A block with no articulation point has no internal cut vertex, so one shaft can be destroyed by the collapse of the only vertex holding it; two shafts always survive and any pair works, giving `size*(size-1)/2` choices.
4. Blocks with two or more articulation points are guarded by the shafts forced in their leaf blocks, so they add no shaft and one way each.
5. The choices are independent across blocks, so the numbers of shafts add and the numbers of ways multiply.

## Code

```cpp
                        if (low[u] >= disc[p]) {
                            if (parentEdge[p] != -1) articulation[p] = 1;
                            std::vector<int> vertices;
                            for (;;) {
                                int id = edgeStack.back();
                                edgeStack.pop_back();
                                vertices.push_back(edges[id].first);
                                vertices.push_back(edges[id].second);
                                if (id == parentEdge[u]) break;
                            }
                            blocks.push_back(std::move(vertices));
                        }
```

```cpp
            if (cuts == 0) {
                if (distinct == 1) {
                    ++shafts;
                } else {
                    shafts += 2;
                    ways *= static_cast<unsigned long long>(distinct) *
                            static_cast<unsigned long long>(distinct - 1) / 2;
                }
            } else if (cuts == 1) {
                ++shafts;
                ways *= static_cast<unsigned long long>(distinct - 1);
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in tunnels plus junctions |
| space | linear in tunnels plus junctions |
