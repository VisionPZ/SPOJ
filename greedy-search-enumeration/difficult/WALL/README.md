# WALL — Castle Wall (SPOJ)

<https://www.spoj.com/problems/WALL/>

## Problem

Add straight walls between vertices of a simple concave polygon, spending at most r meters, and maximize the enclosed area. New walls may not cross each other.

Each case gives the vertex count n and budget r, then n integer coordinate pairs in counterclockwise order. Two zeroes end the input. Print the case number and the best area with one decimal.

| item | bound |
|---|---|
| vertices n | 5 to 64 |
| budget r | 0 to 400 meters |
| coordinates | 0 to 100 |
| judge limit | 1000 ms, 1536 MB |

Every useful new wall is a chord that closes a dent along the boundary chain between its endpoints.

Sample input:

```
5 4
0 0
4 0
4 4
2 2
0 4
8 80
45 41
70 31
86 61
72 64
80 79
40 80
8 94
28 22
0 0
```

Sample output:

```
Case 1: 16.0
Case 2: 3375.0
```

## Idea

Patch the dents like a tailor joining fabric edges around a loop, anchored at an extreme hull vertex so almost every optimal solution starts at index 0. Every optimal set of non-crossing exterior walls is a cyclic sequence of disjoint chords around the boundary, never nested inside each other.

Rotating the lexicographically smallest vertex to index 0 places a convex-hull vertex at the seam. Fixing the lowest kept vertex `start` turns the cycle into a 1D chain from `start` to `n - 1`. At each vertex `pos`, `frontier[pos]` keeps the Pareto-optimal `(wallLength, extraDoubleArea)` pairs within budget `r`. Before sweeping `start`, a quick backward pass computes `maxRemGain[pos]` and `minCloseLen[pos]`, letting the sweep skip any `start` or intermediate state that cannot beat `bestExtraArea` within budget.

A 2D interval DP multiplies pairs of frontiers across O(n^3) splits, whereas the anchored 1D chain DP makes single-chord transitions linear in frontier size and prunes dominated or hopeless states immediately.

Takeaway: rotate a hull vertex to index 0, run a 1D Pareto-frontier DP with exact suffix upper bounds, and close each chain back to `start`.

## Why It Works

1. The polygon is counterclockwise, so its signed double area `prefixArea[n]` is positive.
2. Any non-crossing set of useful exterior chords forms a cyclic subsequence of vertices `v_0 < v_1 < ... < v_{k-1}` with `start = v_0`.
3. Replacing the boundary chain `i .. j` by the chord `(i, j)` changes the double area by `gainTable[i][j] = -(prefixArea[j] - prefixArea[i] + cross(j, i))`.
4. A chord with `gainTable[i][j] <= 0` can never improve the answer over keeping the original boundary edges at zero cost.
5. `maxRemGain[pos]` is an exact upper bound on the remaining gain from `pos` to `start + n`, and `minCloseLen[pos]` is a lower bound on the remaining wall length needed to close the cycle, so discarding any pair with `len + minCloseLen[pos] > budgetLimit` or `gain + maxRemGain[pos] <= bestExtraArea` is exact.
6. Closing from `pos` back to `start + n` uses either the original edge `(n - 1, n)` when `start == 0` or the closing chord `(pos, start + n)`.

| term | meaning |
|---|---|
| `prefixArea` | running sum of cross products over doubled vertices |
| `gainTable` | precomputed double-area gain of chord `(start, end)` |
| `distTable` | precomputed Euclidean length of chord `(start, end)` |
| `maxRemGain` | upper bound on remaining gain from `pos` to `start + n` |
| `minCloseLen` | lower bound on remaining length needed to close at `start + n` |
| `frontier` | nondominated affordable pairs reaching each vertex from `start` |

A worked example uses the first sample. The pentagon has area 12, with a triangular dent at vertex `(2, 2)`. Starting at vertex 0, the chord from `(4, 4)` to `(0, 4)` measures 4 meters and adds area 4. The printed result is `16.0`.

## Code

**Input and Pareto pruning.** Fast `fread` parsing reads all cases, and `prunePairs` keeps only strictly improving `(wallLength, extraDoubleArea)` pairs.

```cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <vector>

using namespace std;

static constexpr size_t ioBufferSize = 1 << 17;
static char readBuffer[ioBufferSize];
static size_t readPos = 0;
static size_t readLen = 0;

static inline char nextChar() {
  if (readPos >= readLen) {
    readLen = fread(readBuffer, 1, ioBufferSize, stdin);
    readPos = 0;
    if (readLen == 0) {
      return '\0';
    }
  }
  return readBuffer[readPos++];
}

static inline int nextInt() {
  char ch = nextChar();
  while (ch != '\0' && (ch < '0' || ch > '9')) {
    ch = nextChar();
  }
  int value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = nextChar();
  }
  return value;
}

struct GainPair {
  double wallLength;
  int64_t extraDoubleArea;
};

static inline bool comparePairs(const GainPair& left, const GainPair& right) {
  if (left.wallLength != right.wallLength) {
    return left.wallLength < right.wallLength;
  }
  return left.extraDoubleArea > right.extraDoubleArea;
}

static void prunePairs(vector<GainPair>& candidates, vector<GainPair>& target) {
  sort(candidates.begin(), candidates.end(), comparePairs);
  target.clear();
  int64_t bestSoFar = -1;
  for (const GainPair& candidate : candidates) {
    if (candidate.extraDoubleArea > bestSoFar) {
      target.push_back(candidate);
      bestSoFar = candidate.extraDoubleArea;
    }
  }
}
```

Sorting by ascending length and descending gain ensures the first entry at any length has the highest area.

**Hull anchoring, bounds, and 1D chain DP.** Rotating an extreme vertex to index 0 minimizes wrap-around chords, and suffix bounds prune hopeless states before sorting.

```cpp
    for (int start = 0; start < vertexCount; ++start) {
      int endTarget = start + vertexCount;
      bool hasValidClose = (start == 0);
      for (int pos = vertexCount - 1; pos >= start; --pos) {
        int64_t bestGain = -1;
        double bestLen = infLength;
        if (pos == vertexCount - 1 && start == 0) {
          bestGain = 0;
          bestLen = 0.0;
        }
        if (pos > start && !(start == 0 && pos == vertexCount - 1)) {
          if (gainTable[pos][endTarget] > 0 && distTable[pos][endTarget] <= budgetLimit) {
            hasValidClose = true;
            if (gainTable[pos][endTarget] > bestGain) {
              bestGain = gainTable[pos][endTarget];
            }
            if (distTable[pos][endTarget] < bestLen) {
              bestLen = distTable[pos][endTarget];
            }
          }
        }
        if (pos + 1 < vertexCount && maxRemGain[pos + 1] >= 0) {
          if (maxRemGain[pos + 1] > bestGain) {
            bestGain = maxRemGain[pos + 1];
          }
          if (minCloseLen[pos + 1] < bestLen) {
            bestLen = minCloseLen[pos + 1];
          }
        }
        for (int next = pos + 2; next < vertexCount; ++next) {
          if (maxRemGain[next] >= 0 && gainTable[pos][next] > 0 && distTable[pos][next] <= budgetLimit) {
            int64_t candGain = gainTable[pos][next] + maxRemGain[next];
            if (candGain > bestGain) {
              bestGain = candGain;
            }
            double candLen = distTable[pos][next] + minCloseLen[next];
            if (candLen < bestLen) {
              bestLen = candLen;
            }
          }
        }
        maxRemGain[pos] = bestGain;
        minCloseLen[pos] = bestLen;
      }

      if (!hasValidClose || maxRemGain[start] <= bestExtraArea || minCloseLen[start] > budgetLimit) {
        continue;
      }

      frontier[start].clear();
      frontier[start].push_back(GainPair{0.0, 0});
      for (int pos = start + 1; pos < vertexCount; ++pos) {
        if (maxRemGain[pos] < 0 || minCloseLen[pos] > budgetLimit) {
          frontier[pos].clear();
          continue;
        }
        double maxAllowedLen = budgetLimit - minCloseLen[pos];
        int64_t remUpper = maxRemGain[pos];
        candidates.clear();
        for (const GainPair& prevPair : frontier[pos - 1]) {
          if (prevPair.wallLength > maxAllowedLen) {
            break;
          }
          if (prevPair.extraDoubleArea + remUpper > bestExtraArea) {
            candidates.push_back(prevPair);
          }
        }
        for (int prev = start; prev <= pos - 2; ++prev) {
          int64_t chordGain = gainTable[prev][pos];
          if (chordGain <= 0) {
            continue;
          }
          double chordLen = distTable[prev][pos];
          if (chordLen > maxAllowedLen) {
            continue;
          }
          for (const GainPair& prevPair : frontier[prev]) {
            double totalLen = prevPair.wallLength + chordLen;
            if (totalLen > maxAllowedLen) {
              break;
            }
            int64_t totalGain = prevPair.extraDoubleArea + chordGain;
            if (totalGain + remUpper > bestExtraArea) {
              candidates.push_back(GainPair{totalLen, totalGain});
            }
          }
        }
        prunePairs(candidates, frontier[pos]);
      }

      if (start == 0 && !frontier[vertexCount - 1].empty()) {
        int64_t tailGain = frontier[vertexCount - 1].back().extraDoubleArea;
        if (tailGain > bestExtraArea) {
          bestExtraArea = tailGain;
        }
      }

      for (int pos = start + 1; pos < vertexCount; ++pos) {
        if (start == 0 && pos == vertexCount - 1) {
          continue;
        }
        int64_t closeGain = gainTable[pos][endTarget];
        if (closeGain <= 0) {
          continue;
        }
        double closeLen = distTable[pos][endTarget];
        if (closeLen > budgetLimit) {
          continue;
        }
        for (const GainPair& prevPair : frontier[pos]) {
          if (prevPair.wallLength + closeLen > budgetLimit) {
            break;
          }
          int64_t totalGain = prevPair.extraDoubleArea + closeGain;
          if (totalGain > bestExtraArea) {
            bestExtraArea = totalGain;
          }
        }
      }
    }
```

Breaking out of the sorted frontier loop as soon as `totalLen > maxAllowedLen` skips all unaffordable states.

## Complexity

Let `n <= 64` be the vertex count and `F` be the maximum surviving Pareto frontier size.

| phase | time | space |
|---|---|---|
| chord table precomputation | O(n^2) | O(n^2) |
| suffix bounds and 1D chain DP | O(n^3 * F) worst case, near O(n^2 * F) with hull anchoring | O(n * F) |
| total | O(n^3 * F) | O(n^2 + n * F) |

A 2D interval DP multiplies pairs of frontiers in O(n^3 * F^2) time and O(n^2 * F) space, whereas the anchored 1D chain DP is linear in `F` and prunes most non-zero starts immediately.
