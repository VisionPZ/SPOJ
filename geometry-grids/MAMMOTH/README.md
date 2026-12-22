# MAMMOTH — Tethering the Mammoths (SPOJ)

https://www.spoj.com/problems/MAMMOTH/

## Problem

A park holds `n` mammoths on clearings linked by `m` undirected alleys. Tie each mammoth to exactly `k` other mammoths using edge-disjoint ropes of length 1 or 2 alleys.

Input starts with `t`, the number of test cases. Each case gives `n`, `m`, and `k`, followed by `m` alley pairs `(ai, bi)`.

For each case, print `case i YES` followed by `(k * n) / 2` rope lines, or print `case i NO`. Each rope line starts with length `l` (`1` or `2`) and lists `l + 1` consecutive clearings.

The table below lists the statement bounds and judge limits.

| Parameter | Value |
| --- | --- |
| Test cases `t` | `1 <= t <= 100` |
| Parameters `k, n, m` | `1 <= k <= n <= m <= 2000` |
| Clearing labels `ai, bi` | `1 <= ai, bi <= n` |
| Time limit | `4.715 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Your score equals the number of test cases answered with a valid `YES`.

Sample input:

```text
3
4 4 2
1 2
2 3
3 1
1 4
4 4 1
1 2
2 3
3 1
1 4
3 3 2
1 2
2 3
3 1
```

Sample output:

```text
case 1 NO
case 2 YES
1 2 3
1 1 4
case 3 NO
```

The sample output scores 1 point, and the best answer scores 2 points (cases 2 and 3).

## Idea

Think of each alley as a wooden track that can connect two ends or carry two ropes through a middle station. Splitting every length-2 rope at its middle clearing turns the problem into a four-state label on each alley.

The program splits the graph into connected components (separate islands) and solves each component independently. It picks an exact solver for `k = 1` (spanning tree pairing) and for tight degrees (Edmonds blossom matching).

For general cases, it first tries a length-1 `k`-factor with alternating paths, then runs a deterministic four-state local search with blossom pairing at middle clearings. A naive search tries subsets of length-1 and length-2 paths directly, which explodes exponentially as `m` grows.

## Why It Works

1. Every rope joins two mammoths inside the same connected component, so components never interact.
2. Any component with `|C| <= k` or odd `k * |C|` is impossible. So is a component with fewer than `(k * |C|) / 2` alleys or minimum degree below `k`.
3. For `k = 1`, rooting a spanning tree and pairing siblings from leaves upward produces valid length-2 and length-1 ropes whenever `|C|` is even.
4. Every length-2 rope uses two alleys at its middle clearing, so a clearing needs `deg(v) - k >= 2` to act as a middle.
5. If no clearing can be a middle, every rope has length 1. Deleting a perfect matching on `deg(v) = k + 1` clearings gives an exact solution.
6. Assigning each alley a state keeps `endDeg[v] = k` and `midDeg[v]` even, so half-ropes arriving at `v` pair up cleanly.
7. A hash set tracks every unordered endpoint pair `(u, v)` so no two ropes tie the same pair of mammoths.
8. Every candidate solution passes a local verifier before printing `YES`, so impossible or broken candidates never emit a wrong answer.

The table below lists the four alley states and their degree contributions.

| State | Meaning | Effect on `u` | Effect on `v` |
| --- | --- | --- | --- |
| `0` | Unused alley | none | none |
| `1` | Length-1 rope `(u, v)` | `endDeg[u] + 1` | `endDeg[v] + 1` |
| `2` | Half-rope ending at `u`, middle `v` | `endDeg[u] + 1` | `midDeg[v] + 1` |
| `3` | Half-rope ending at `v`, middle `u` | `midDeg[u] + 1` | `endDeg[v] + 1` |

This encoding tracks endpoints and middle parity in constant time per alley flip.

Worked example on the three sample cases:

- Case 1 (`n=4, m=4, k=2`): clearing 4 has degree 1, which is below `k = 2`. Output: `case 1 NO`.
- Case 2 (`n=4, m=4, k=1`): BFS tree rooted at 1 has children `[2, 3, 4]`. Siblings 2 and 3 form rope `2 2 1 3`, and child 4 pairs with root 1 as `1 4 1`. Output: `case 2 YES`.
- Case 3 (`n=3, m=3, k=2`): `edgeCount == needed == 3` and every clearing has degree 2. All three alleys become length-1 ropes: `1 1 2`, `1 2 3`, `1 3 1`. Output: `case 3 YES`.

Self-loops (`u == v`) are discarded on input because they cannot tie two distinct mammoths. Parallel edges are tracked by unique alley IDs so each alley carries at most one rope.

## Code

Component dispatch checks necessary bounds, handles exact special cases first, and runs the general solver last.

```cpp
 bool solve(vector<Rope> &outRopes, int iterBudget, unsigned int seedBase) {
  if (nodeCount <= targetDeg || ((targetDeg * nodeCount) & 1) != 0) return false;
  int needed = (targetDeg * nodeCount) / 2;
  if (edgeCount < needed || !hasDistanceTwoBound()) return false;
  if (targetDeg == 1) return solveK1(outRopes) && verifyLocalRopes(outRopes);
  bool anyMid = false;
  for (int v = 0; v < nodeCount; v++) {
   if (maxMid[v] >= 2) { anyMid = true; break; }
  }
  if (edgeCount == needed || !anyMid) return solveNoMidExact(outRopes);
  return solveGeneral(outRopes, iterBudget, seedBase);
 }
```

The `maxMid[v]` bound rejects middle assignments on clearings that lack two spare alleys. This function runs in linear time over the component before entering search.

The four-state update maintains `endDeg`, `midDeg`, and an `O(1)` defect list on every state flip.

```cpp
 void addContrib(int edgeId, int stateVal, int sign) {
  if (stateVal == 0) return;
  int u = edgeU[edgeId];
  int v = edgeV[edgeId];
  if (stateVal == 1) {
   endDeg[u] += sign;
   endDeg[v] += sign;
  } else if (stateVal == 2) {
   endDeg[u] += sign;
   midDeg[v] += sign;
  } else {
   midDeg[u] += sign;
   endDeg[v] += sign;
  }
 }
```

Passing `sign = -1` removes the old state and `sign = +1` applies the new state. Each flip touches only two clearings and never scans the graph.

For `k = 1`, bottom-up pairing on a BFS spanning tree constructs an exact solution without recursion.

```cpp
   size_t idx = 0;
   while (idx + 1 < pending.size()) {
    Rope rope;
    rope.length = 2;
    rope.firstNode = pending[idx];
    rope.midNode = node;
    rope.lastNode = pending[idx + 1];
    outRopes.push_back(rope);
    unpaired[pending[idx]] = 0;
    unpaired[pending[idx + 1]] = 0;
    idx += 2;
   }
   if (idx < pending.size()) {
    Rope rope;
    rope.length = 1;
    rope.firstNode = pending[idx];
    rope.midNode = -1;
    rope.lastNode = node;
    outRopes.push_back(rope);
    unpaired[pending[idx]] = 0;
    unpaired[node] = 0;
   }
```

Sibling pairs never touch the parent alley, leaving it free for higher levels. Any single leftover child pairs with its parent via a length-1 rope.

When no clearing can host a middle segment, `solveNoMidExact` reduces the graph to a matching on `deg(v) = k + 1` clearings.

```cpp
  for (int v = 0; v < nodeCount; v++) {
   if (inSub[v] && !matchedOut[v]) {
    subIdx[v] = (int)subNodes.size();
    subNodes.push_back(v);
   }
  }
  if ((subNodes.size() & 1U) != 0U) return false;
  if (!subNodes.empty()) {
   matcher.init((int)subNodes.size());
   for (int i = 0; i < edgeCount; i++) {
    if (!active[i] || !simpleEdge[i]) continue;
    int u = edgeU[i];
    int v = edgeV[i];
    if (subIdx[u] != -1 && subIdx[v] != -1) matcher.addEdge(subIdx[u], subIdx[v]);
   }
   if (matcher.solvePerfect() * 2 != (int)subNodes.size()) return false;
```

Parallel edges of multiplicity 2 force one copy out before matching, and multiplicity 3 or more fails immediately. Edmonds blossom matching finds a perfect matching in general graphs, including odd cycles.

## Complexity

The table below lists time and space cost per phase for one test case with `n` clearings and `m` alleys.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input and component split | `O(n + m)` | `O(n + m)` |
| Exact `k = 1` tree pairing | `O(n + m)` | `O(n + m)` |
| Exact no-middle blossom matching | `O(n * m)` worst case | `O(n + m)` |
| General `k`-factor and 4-state search | `O(B + R * m)` bounded | `O(n + m)` |
| Local certificate check | `O(n + m)` | `O(n + m)` |
| **Total per case** | **`O(n * m + B)` bounded** | **`O(n + m)`** |

Here `B` is the fixed per-case step budget and `R` is the small restart count. A brute-force search over path subsets takes exponential time in `m`, whereas bounded search keeps every case fast and deterministic.
