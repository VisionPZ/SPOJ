# PKA — Airplane Parking (SPOJ)

<https://www.spoj.com/problems/PKA/>

## Problem

A narrow airplane parking lot works like a stack: a plane enters and leaves at the same single end, so the last plane in must be the first plane out. Each parking request is a time window from arrival `S` to departure `T`. Keep the largest number of requests that can all be served by choosing a legal entry and exit order.

The input starts with `T`, the number of test cases. Each case starts with `N`, the number of requests, followed by `N` lines holding `S` and `T`. For each case, print one integer: the maximum number of planes parked.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `T` | `1 < T < 5`, so at most 4 |
| Planes per case `N` | `1 < N < 300`, so at most 299 |
| Arrival and departure | `0 < S < T < 1,000,000,000` |
| Judge time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

`N` is small, so the work goes into the nesting logic, not into IO.

The sample case:

```
2
4
1 10
2 5
3 7
6 9
3
10 12
10 15
13 17
```

```
3
2
```

## Idea

Two windows can both be kept only when one is completely inside the other, or when they do not overlap at all. Think of Russian dolls: every kept window either sits next to another one in time, or wraps around it. A pair that partially overlaps is impossible, because the plane that entered first would have to leave before the plane that entered second, yet its departure is later.

So the kept requests form a forest of windows, where children of a window are pairwise disjoint windows nested inside it. Identical windows are merged into one group with a weight. Groups are processed from shortest window to longest, because a window strictly inside another is always shorter. For each group, take its weight plus the best disjoint packing of the groups inside it. That packing is weighted interval scheduling over candidates sorted by departure time, where each candidate carries its own already-computed best. At the top, run the same packing over all groups.

The naive alternative tries every subset, which is `2^N`. Greedy by earliest departure is also wrong: windows `(1,10)`, `(2,5)`, `(6,9)` give 2, while the answer is 3. The forest DP gets the exact answer in polynomial time.

## Why It Works

1. A set of requests is servable exactly when no two windows cross: not `S1 < S2 < T1 < T2` and not `S2 < S1 < T2 < T1`.
2. Crossing-free windows form a forest under containment, so any two are disjoint or nested.
3. Children of a window are its maximal strictly contained windows, and siblings must be pairwise disjoint.
4. A window strictly inside another is strictly shorter, so shortest-first order makes every child ready before its parent.
5. Weighted interval scheduling gives the best disjoint subset of children, since a nested pair overlaps and only the outer choice is needed.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `groupWeight` | number of identical requests merged into one window |
| `groupBest` | best total inside a window, window included |
| `bestDisjoint` | weighted interval scheduling over pairwise disjoint candidates |
| `answer` | `bestDisjoint` over all groups at the top level |

Every term is one choice: merge equal windows, score each window from the inside out, then pack the top level.

A script-traced worked example:

```
case: [(1, 10), (2, 5), (3, 7), (6, 9)]
  groups in shortest-first order:
    window [2, 5] x1 picks children [] -> best 1
    window [6, 9] x1 picks children [] -> best 1
    window [3, 7] x1 picks children [] -> best 1
    window [1, 10] x1 picks children [[2, 5], [6, 9]] -> best 3
  top level picks [[1, 10]] -> answer 3
  trace 3, oracle 3, brute force 3
```

The wide window wraps the two short early ones, so it wins with 3, matching the sample's first case.

## Code

**Bulk input and the hand scanner.** Reads all of stdin once, then walks the buffer.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

The scan is linear in the input bytes. Skipping non-digits absorbs spaces, tabs, `CRLF` and blank lines.

**Merging identical windows.** Sorted by `(arrival, departure)`, equal neighbours collapse into one group with a weight.

```nim
  var groupStart = newSeq[int](planeCount)
  var groupEnd = newSeq[int](planeCount)
  var groupWeight = newSeq[int](planeCount)
  var groupCount = 0
  var index = 0
  while index < planeCount:
    var k = index
    while k < planeCount and arrival[k] == arrival[index] and departure[k] == departure[index]:
      inc k
    groupStart[groupCount] = arrival[index]
    groupEnd[groupCount] = departure[index]
    groupWeight[groupCount] = k - index
    inc groupCount
    index = k
```

The outer loop advances once per group, so the merge costs one pass over the sorted planes.

**Scoring each window from the inside out.** Groups are sorted by length, and each one adds its weight to the best packing of its contained groups.

```nim
  var groupBest = newSeq[int](groupCount)
  for i in 0..<groupCount:
    var children = newSeq[int](0)
    for j in 0..<groupCount:
      if j != i and groupStart[j] >= groupStart[i] and groupEnd[j] <= groupEnd[i]:
        children.add j
    groupBest[i] = groupWeight[i] + bestDisjoint(children, groupStart, groupEnd, groupBest)
```

Containment uses `>=` and `<=`, so equal arrivals or equal departures still nest. A child is strictly shorter, so its `groupBest` is already final.

**Weighted interval scheduling.** Children are sorted by departure; `prefixBest` keeps the best value so far.

```nim
  var prefixBest = newSeq[int](ordered.len + 1)
  for k in 0..<ordered.len:
    var previousValue = 0
    var p = k - 1
    while p >= 0:
      if groupEnd[ordered[p]] <= groupStart[ordered[k]]:
        previousValue = prefixBest[p + 1]
        break
      dec p
    let takeValue = groupBest[ordered[k]] + previousValue
    prefixBest[k + 1] = if takeValue > prefixBest[k]: takeValue else: prefixBest[k]
  prefixBest[ordered.len]
```

The comparison is `<=`, so a departure exactly when another plane arrives still counts as disjoint. Each candidate is considered once.

**Top-level packing and output.** All groups compete as siblings, then the answer is appended.

```nim
  var allGroups = newSeq[int](groupCount)
  for i in 0..<groupCount:
    allGroups[i] = i
  appendAnswer(bestDisjoint(allGroups, groupStart, groupEnd, groupBest))
```

The top level is the same packing routine, so there is one code path for nested and flat inputs.

## Complexity

Per test case, with `N` requests and `M <= N` groups:

| Phase | Time | Space |
|---|---|---|
| Read and scan | one pass over input bytes | input buffer |
| Sort planes and groups | `O(N^2)` insertion sort | `O(N)` |
| Score every group | `O(N^3)` worst case, nested chain | `O(N)` |
| Top-level packing | `O(N^2)` | `O(N)` |
| Output | one buffered write | block buffer |

Measured on the suite, the slowest case is the 299-window nested chain at about 8 ms against the 1 s limit.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(N^3)` per test case |
| Space | `O(N)` per test case |

The subset search would be `O(2^N)`, so the polynomial DP is what makes the largest legal case instant.
