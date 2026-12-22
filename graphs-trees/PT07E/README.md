# PT07E - Yet another computer network problem (SPOJ)

https://www.spoj.com/problems/PT07E/

## Problem

Given an undirected weighted graph with `N` computers and `M` candidate wires, build a spanning tree whose maximum vertex degree stays at or below `B`.

For case `i` with weight `w[i] = i`, let `C[i]` be total wire cost and `M[i]` be maximum degree.
If `M[i] <= B`, the score is `w[i] * C[i]`.
Otherwise, the score is `(w[i] + 10) * C[i] * M[i]`, or `4 * 10^9` when `M[i]` exceeds a hidden cap `U[i]`.

Print `C M` on the first line.
Then print the `N - 1` tree edges as `u v` pairs.

The table below lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Computers `N` | `1 <= N <= 10^4` |
| Wires `M` | `1 <= M <= 10^5` |
| Degree bound `B` | `1 <= B <= N` |
| Wire cost `c` | `1 <= c <= 20000` |
| Time limit | 1220 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

All edge weights and degrees are positive integers.

Sample input:

```
3 3 2
1 2 1
2 3 1
1 3 5
```

Sample output:

```
2 2
1 2
2 3
```

## Idea

Think of a toll booth at each overloaded computer that charges extra whenever a wire attaches there.
The solver runs Lagrangian relaxation (vertex-price multipliers) with deflected subgradient updates and lazy global MST pricing over a compact working edge set.
It costs `O(W * p + N)` per step on the working set `W`, which avoids sorting all `M` edges on every iteration.
Running plain degree-capped Kruskal once gets trapped at greedy hubs and leaves large cost gaps.

## Why It Works

1. Removing self-loops and keeping only the cheapest wire per vertex pair shrinks the graph without changing optimal trees.
2. Adding integer multipliers `lamInt[u] + lamInt[v]` to scaled wire cost gives an exact lower bound `lagObj = lagSum - degreeBound * sumLam`.
3. When the working tree `curTree` satisfies `reducedCost >= maxTreeRc` for every edge outside `workSet`, it equals the global MST by the cycle property.
4. Deflected subgradient updates blend the current degree excess with the previous direction, which cuts zigzagging and reaches tight lower bounds fast.
5. Whenever `bestMaxDeg <= degreeBound` and `bestCost <= bestExactCeilLb`, integer arithmetic proves the tree is optimal and stops early.
6. For `B = 2`, the solver stitches cheap path fragments, runs Posa rotations if needed, and polishes the path with 2-opt, end-flips, and node relocations.
7. For `B >= 3`, exact single-vertex repair reduces excess degree by minimum cost delta, and a Link-Cut Tree applies remaining improving 1-swaps.

The table below maps the main solver variables to their roles.

| Variable | Meaning |
| --- | --- |
| `edgeU`, `edgeV`, `edgeC` | Deduplicated undirected edges and minimum costs |
| `workSet` | Compact active edge subset used in fast iterations |
| `lamInt`, `bestLamInt` | Scaled integer dual multipliers for vertex degree caps |
| `bestExactCeilLb` | Proven integer lower bound from exact global pricing |
| `lctNodes`, `slotEdge` | Link-Cut Tree nodes and active tree edge slots |

Each variable lives in a flat array to avoid per-edge heap allocation.

Worked example on the sample input (`N = 3, M = 3, B = 2`):

1. Deduplication keeps `(1, 2, 1)`, `(2, 3, 1)`, and `(1, 3, 5)`.
2. Sorting by cost orders the edges as `(1, 2)`, `(2, 3)`, `(1, 3)`.
3. Kruskal picks `(1, 2)` and `(2, 3)` for total cost `2` and degrees `[1, 2, 1]`.
4. The maximum degree is `2 <= B`, so the solver outputs `2 2` followed by both edges directly.

## Code

Candidate tree comparison:

```cpp
static inline bool isBetterTree(int64_t costFirst, int degFirst, int64_t costSecond, int degSecond) {
  bool feasibleFirst = degFirst <= degreeBound, feasibleSecond = degSecond <= degreeBound;
  if (feasibleFirst != feasibleSecond) return feasibleFirst;
  return feasibleFirst ? (costFirst < costSecond || (costFirst == costSecond && degFirst < degSecond)) : (degFirst < degSecond || (degFirst == degSecond && costFirst < costSecond));
}
```

- Prefers any tree with `deg <= degreeBound` over any infeasible tree.
- Breaks feasible ties by lower total cost, then lower maximum degree.
- Runs in `O(1)` time.

12-bit LSD radix sort for scaled edge keys:

```cpp
  for (int shift = 0; (maxKey >> shift) > 0; shift += RadixBits) {
    memset(radixCount, 0, sizeof(radixCount));
    for (int i = 0; i < count; i++) radixCount[(keys[src[i]] >> shift) & RadixMask]++;
    int running = 0;
    for (int bucket = 0; bucket < RadixBuckets; bucket++) { int bucketSize = radixCount[bucket]; radixCount[bucket] = running; running += bucketSize; }
    for (int i = 0; i < count; i++) { int edgeIndex = src[i]; dst[radixCount[(keys[edgeIndex] >> shift) & RadixMask]++] = edgeIndex; }
    swap(src, dst);
    swapped = !swapped;
  }
```

- Sorts `count` edge indices in 2 passes for keys under `2^24` and 3 passes up to `2^36`.
- Uses `swap(src, dst)` to avoid copying back on even pass counts.
- Costs `O(count + RadixBuckets)` per pass.

Lazy exact global MST pricing inside the Lagrangian loop:

```cpp
      if (doPrice) {
        violating.clear();
        if (spanned) {
          for (int edgeIndex = 1; edgeIndex <= edgeCount; edgeIndex++) {
            if (inWork[edgeIndex]) continue;
            int64_t reducedCost = costScaled[edgeIndex] + lamInt[edgeU[edgeIndex]] + lamInt[edgeV[edgeIndex]];
            if (reducedCost < maxTreeRc) {
              keys[edgeIndex] = reducedCost;
              violating.push_back(edgeIndex);
            }
          }
        }
        if (!spanned || !violating.empty()) {
          if (spanned && int(violating.size()) <= 18000) {
            mergeOrder = curTree;
            mergeOrder.insert(mergeOrder.end(), violating.begin(), violating.end());
          } else {
            mergeOrder = costOrder;
            fillAllReducedKeys(lamInt);
          }
          radixSortEdges(mergeOrder, keys, int(mergeOrder.size()));
          runKruskal(mergeOrder, int(mergeOrder.size()), curTree, curDeg, realCost, maxDeg, lagSum, keys, maxTreeRc);
          for (int edgeIndex : curTree) addToWork(edgeIndex);
        }
        exactGlobal = true;
      }
```

- Scans edges outside `workSet` and flags every edge cheaper than `maxTreeRc`.
- Re-runs Kruskal on `curTree` plus `violating` to recover the exact global MST.
- Adds every new global MST edge to `workSet` so future steps reuse it.

Deflected subgradient multiplier update:

```cpp
      double beta = (dNorm2 > 1e-9 && gDotD < 0.0) ? (-1.2 * gDotD / dNorm2) : 0.0;
      double nextDNorm2 = 0.0;
      for (int v = 1; v <= vertexCount; v++) {
        direction[v] = double(curDeg[v] - degreeBound) + beta * direction[v];
        nextDNorm2 += direction[v] * direction[v];
      }
      if (nextDNorm2 < 1e-9) break;
      double lagRef = double(lagObj) / double(CostScale);
      double bestLagRef = double(bestLagObj) / double(CostScale);
      double ubTarget = (bestMaxDeg <= degreeBound && double(bestCost) <= max(lagRef, bestLagRef) * 1.25)
                            ? (double(bestCost) * 1.0005)
                            : max(double(mstCost) * 1.6, lagRef * 1.08);
      double gap = max(double(max<int64_t>(8, avgCost)), ubTarget - lagRef) * double(CostScale);
      double stepSize = stepScale * gap / nextDNorm2;
      for (int v = 1; v <= vertexCount; v++) {
        lam[v] = max(0.0, min(double(MaxMultiplier), lam[v] + stepSize * direction[v]));
      }
```

- Deflects the step direction when the new gradient opposes the previous direction.
- Clamps `ubTarget` so loose initial upper bounds cannot cause runaway multiplier steps.
- Keeps every multiplier inside `[0, MaxMultiplier]` to prevent integer overflow.

## Complexity

Let `N` be the number of vertices, `M` the input edges, `E <= M` unique edges, and `W <= 30000` the active edge set.

The table below gives time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and deduplicate | `O(M)` | `O(M + N)` |
| Initial MST and working set | `O(E * p + N)` | `O(E + N)` |
| Deflected subgradient loop | `O(I * (W * p + N) + P * E)` | `O(E + N)` |
| Repair and local search | `O(E + W log N)` | `O(E + N)` |
| Total | `O(I * W * p + P * E)` | `O(M + N)` |

Here `p <= 3` is the radix pass count, `I` is the fixed iteration cap, and `P` is the count of exact pricing scans.
Sorting and running Kruskal over all `E` edges on every iteration would multiply the inner loop cost by `E / W`.
