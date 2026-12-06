# BNMT — Binary Matrix (SPOJ)
<https://www.spoj.com/problems/BNMT/>

## Problem

Flip the fewest cells so every row holds the same count of ones and every column holds the same count of ones. Report that minimum, or minus one when no target exists.

Input starts with the test count. Each case gives row count and column count, then one binary row per line. Output uses the form `Case X: R` with a one-based case number.

| item | bound |
|---|---|
| test cases T | about 1000 |
| rows r | 1 to 40 |
| columns c | 1 to 40 |
| judge limit | 1000 ms, 1536 MB |

A row may be written with spaces between bits or as one compact string.

Sample input:

```
3
2 3
111
111
3 3
011
011
011
2 3
001
000
```

Sample output:

```
Case 1: 0
Case 2: 3
Case 3: 1
```

## Idea

Balancing a binary matrix from its current state is like moving spare coins only between unbalanced accounts instead of recounting every coin from zero. Every legal target `(rowTarget, colTarget)` must satisfy `r * rowTarget = c * colTarget`, and any valid flip sequence needs at least `max(sum |rowSums[i] - rowTarget|, sum |colSums[j] - colTarget|)` flips. Sort candidates by that tight lower bound and skip any candidate that cannot beat the best answer so far. For each remaining candidate, build a residual circulation network directly on the current row/column surpluses and deficits, where every cell edge has unit cost `+1`, and solve it with Dijkstra potentials plus Dinic blocking-flow augmentation. Only the small imbalance flow is pushed instead of all `r * rowTarget` ones.

## Why It Works

1. Equal row counts `R` and equal column counts `C` force `r * R = c * C`, so `R` steps by `c / gcd(r, c)` and `C` steps by `r / gcd(r, c)`.
2. Every flip changes one row sum and one column sum by 1, so `max(sum |rowSums[i] - R|, sum |colSums[j] - C|)` is a valid lower bound on total flips.
3. Starting from the given matrix, a `0` cell at `(i, j)` gives an edge `row i -> col j` of capacity 1 and cost 1 (flipping `0 -> 1` adds 1 to row `i` and column `j`), and a `1` cell gives `col j -> row i` of capacity 1 and cost 1 (flipping `1 -> 0` removes 1 from row `i` and column `j`).
4. Connecting `source` to deficit rows (`rowSums[i] < R`) and surplus columns (`colSums[j] > C`), and surplus rows (`rowSums[i] > R`) and deficit columns (`colSums[j] < C`) to `sink`, gives equal supply and demand `neededFlow = sum max(0, R - rowSums[i]) + sum max(0, colSums[j] - C)`.
5. Because all initial edge costs are non-negative (`0` or `1`), dense O(V^2) Dijkstra with Johnson potentials finds shortest paths in `V <= 82` nodes, Dinic-style DFS saturates all shortest paths at once, and early exit aborts as soon as `totalFlips + remaining * pathCost >= bestAnswer`.

| term | meaning |
|---|---|
| `rowTarget`, `colTarget` | candidate uniform counts of ones per row and column |
| `lowerBound` | `max(rowBound, colBound)` used to sort and prune candidates |
| `neededFlow` | total imbalance flow routed through the residual flip network |
| `minFlipsForTarget` | primal-dual min-cost flow solver with early cutoff at `bestAnswer` |

For the second sample (`3 x 3` with column 0 all zeros and columns 1 and 2 all ones):

| step | visible value |
|---|---|
| row sums and col sums | `[2, 2, 2]` and `[0, 3, 3]` |
| best candidate `(R, C)` | `(3, 3)` (or `(2, 2)` with lower bound `4`) |
| `lowerBound` for `(3, 3)` | `max(3, 3) = 3` |
| `neededFlow` | 3 (each row needs +1, col 0 needs +3) |
| shortest paths | 3 unit-cost `0 -> 1` flips in column 0, total 3 |

Sorting candidates by `lowerBound` evaluates the tightest targets first and prunes nearly all other targets in O(1) time.

## Code

**Residual flip network and primal-dual flow.** Builds the imbalance graph with unit-cost cell edges, updates potentials via O(V^2) Dijkstra, and saturates shortest paths via DFS.

```cpp
static int minFlipsForTarget(int rowCount, int colCount, const uint8_t *cells, const int *rowSums,
                             const int *colSums, int rowTarget, int colTarget, int bestAnswer) {
  int sourceNode = rowCount + colCount;
  int sinkNode = sourceNode + 1;
  int nodeCount = sinkNode + 1;

  for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
    flowGraph[nodeIdx].clear();
    nodePotential[nodeIdx] = 0;
  }

  int neededFlow = 0;
  for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
    if (rowSums[rowIdx] < rowTarget) {
      int deficit = rowTarget - rowSums[rowIdx];
      addFlowEdge(sourceNode, rowIdx, deficit, 0);
      neededFlow += deficit;
    } else if (rowSums[rowIdx] > rowTarget) {
      addFlowEdge(rowIdx, sinkNode, rowSums[rowIdx] - rowTarget, 0);
    }
  }
  for (int colIdx = 0; colIdx < colCount; ++colIdx) {
    if (colSums[colIdx] > colTarget) {
      int surplus = colSums[colIdx] - colTarget;
      addFlowEdge(sourceNode, rowCount + colIdx, surplus, 0);
      neededFlow += surplus;
    } else if (colSums[colIdx] < colTarget) {
      addFlowEdge(rowCount + colIdx, sinkNode, colTarget - colSums[colIdx], 0);
    }
  }
  if (neededFlow == 0) {
    return 0;
  }

  for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
    const uint8_t *rowCells = cells + rowIdx * colCount;
    for (int colIdx = 0; colIdx < colCount; ++colIdx) {
      if (rowCells[colIdx] == 0) {
        addFlowEdge(rowIdx, rowCount + colIdx, 1, 1);
      } else {
        addFlowEdge(rowCount + colIdx, rowIdx, 1, 1);
      }
    }
  }
```

Reusing static graph arrays eliminates heap allocations across cases and candidates.
All edge costs start at `0` or `+1`, so `nodePotential` begins at zero with no Bellman-Ford pass.

**Candidate pruning and driver.** Ranks legal `(rowTarget, colTarget)` pairs by `lowerBound` and stops once `lowerBound >= bestAnswer`.

```cpp
    int commonDivisor = std::gcd(rowCount, colCount);
    int rowStep = colCount / commonDivisor;
    int colStep = rowCount / commonDivisor;
    int candidateCount = 0;
    for (int rowTarget = 0, colTarget = 0; rowTarget <= colCount; rowTarget += rowStep, colTarget += colStep) {
      int rowBound = 0;
      for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
        rowBound += std::abs(rowSums[rowIdx] - rowTarget);
      }
      int colBound = 0;
      for (int colIdx = 0; colIdx < colCount; ++colIdx) {
        colBound += std::abs(colSums[colIdx] - colTarget);
      }
      candidates[candidateCount++] = {rowTarget, colTarget, std::max(rowBound, colBound)};
    }
    std::sort(candidates, candidates + candidateCount, [](const TargetCandidate &first, const TargetCandidate &second) {
      return first.lowerBound < second.lowerBound;
    });
    int bestAnswer = std::min(oneCount, rowCount * colCount - oneCount);
    for (int candIdx = 0; candIdx < candidateCount; ++candIdx) {
      if (candidates[candIdx].lowerBound >= bestAnswer) {
        break;
      }
      int flips = minFlipsForTarget(rowCount, colCount, cells, rowSums, colSums, candidates[candIdx].rowTarget,
                                    candidates[candIdx].colTarget, bestAnswer);
      if (flips >= 0 && flips < bestAnswer) {
        bestAnswer = flips;
      }
    }
```

Initializing `bestAnswer` to `min(oneCount, r * c - oneCount)` accounts for the all-zero and all-one matrices immediately.

## Complexity

Let `V = r + c + 2 <= 82` and `F` be the imbalance flow (typically much smaller than `r * c`).

| phase | time | space |
|---|---|---|
| candidate ranking | O(gcd(r, c) * (r + c)) | O(c) |
| per evaluated candidate | O(P * (V^2 + r * c)) over P shortest-path phases | O(r * c) |
| I/O | one bulk read and one write | input + output buffers |

| measure | Big O |
|---|---|
| time | O(T * K_eval * P * (r * c + (r + c)^2)) where K_eval is typically 1 to 3 |
| space | O(r * c) |

Running SPFA from zero flow up to `r * rowTarget` for every candidate takes tens of seconds on 1000 random 40x40 matrices. Routing only the imbalance flow with Dijkstra potentials, Dinic blocking augmentation, and tight lower-bound pruning finishes in under 0.1 seconds.
