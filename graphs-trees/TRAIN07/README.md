# TRAIN07 — Training (SPOJ)

https://www.spoj.com/problems/TRAIN07/

## Problem

You receive a road network of cities connected by paved roads forming a tree, plus extra unpaved roads with blocking costs. Find the minimum total cost to block unpaved roads so that no simple cycle has an even number of roads.

Input gives `N` and `M`, then `M` triples `A B C`. Cost `C = 0` marks a paved road that cannot be blocked, and `C > 0` marks an unpaved road with blocking cost `C`. Output a single integer: the smallest total blocking cost.

The table below summarizes the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Cities `N` | `2 <= N <= 1000` |
| Roads `M` | `N - 1 <= M <= 5000` |
| Road cost `C` | `0 <= C <= 10000` |
| Degree per city | at most `10` total roads |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

No road connects a city to itself, and at most one road joins any pair of cities.

Sample input 1:

```text
5 8
2 1 0
3 2 0
4 3 0
5 4 0
1 3 2
3 5 2
2 4 5
2 5 1
```

Sample output 1:

```text
5
```

Sample input 2:

```text
9 14
1 2 0
1 3 0
2 3 14
2 6 15
3 4 0
3 5 0
3 6 12
3 7 13
4 6 10
5 6 0
5 7 0
5 8 0
6 9 11
8 9 0
```

Sample output 2:

```text
48
```

## Idea

Think of each kept unpaved road as claiming its paved tree path like a train route on a single track. Flip the goal to maximize the total cost of kept unpaved roads, then subtract that sum from the total unpaved cost.

Drop every unpaved road whose tree path has odd length, because it already closes an even cycle with the tree. Among the remaining unpaved roads, run bottom-up tree dynamic programming (DP) with a child bitmask to keep the heaviest subset whose tree paths share no tree edge.

A brute-force search over subsets of up to 4001 unpaved roads takes exponential time. Each city has at most 10 roads, so a bitmask over its tree children stays at or below 1024 states.

## Why It Works

Three facts reduce the graph condition to a tree path packing problem.

1. Root the paved tree at city `1` and record each city's `depth`. A non-tree road `(A, B)` closes a cycle of length `depth[A] + depth[B] - 2 * depth[LCA(A, B)] + 1` (LCA is lowest common ancestor). That cycle is odd exactly when `depth[A]` and `depth[B]` share the same parity.
2. Two odd fundamental cycles that share at least one tree edge combine into an even simple cycle via their symmetric difference. Two odd cycles that share zero tree edges lie in separate biconnected components and never form an even simple cycle together.
3. Let `dp[u][mask]` be the maximum weight of kept roads inside the subtree of `u` that avoid the tree edges to children marked in `mask`. A road `(A, B)` with LCA `u` uses at most two child edges of `u` and splits the remaining subtree into independent `dp[par][1 shl childBit[cur]]` terms along each branch.

The formula table lists every term in the recurrence.

| Term | Meaning |
| :--- | :--- |
| `totalUnpavedCost` | Sum of `C` across all unpaved roads |
| `depth[A] and 1` | Parity of city `A` in the rooted tree |
| `dp[u][mask]` | Best kept weight inside subtree `u` excluding child edges in `mask` |
| `bitWeight[b]` | `dp[c][0]` for child `c` assigned bit `b` of `u` |
| `pathGain` | Cost of `(A, B)` plus best compatible subtree weights along its two branches |
| `usedMask` | One-bit or two-bit mask of child edges of `u` claimed by `(A, B)` |
| `totalUnpavedCost - dp[1][0]` | Minimum cost of blocked unpaved roads |

All kept costs stay non-negative and total at most `5 * 10^7`, so 32-bit signed integers hold every state without overflow.

The table below traces Sample 1, where the paved tree is the path `1 - 2 - 3 - 4 - 5` rooted at `1`.

| Unpaved road | Cost | Depth parity | Tree edges used | Status |
| :--- | :--- | :--- | :--- | :--- |
| `(1, 3)` | `2` | `0 == 2` | `(1,2), (2,3)` | candidate |
| `(3, 5)` | `2` | `2 == 4` | `(3,4), (4,5)` | candidate |
| `(2, 4)` | `5` | `1 == 3` | `(2,3), (3,4)` | candidate |
| `(2, 5)` | `1` | `1 != 4` | `(2,3), (3,4), (4,5)` | forced block |

Total unpaved cost is `10`. Keeping `(2, 4)` saves `5`, which beats keeping `(1, 3)` and `(3, 5)` for `4`, so the minimum block cost is `10 - 5 = 5`.

## Code

Input reader and scanner — reads stdin into one string and parses non-negative integers by byte index.

```nim
proc readAllInput(): string =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitCode and charCode <= lastDigitCode:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (charCode - firstDigitCode)
    inc scanPos
  parsedValue
```

This loop skips spaces, tabs, blank lines, and carriage returns in one linear pass.

Tree rooting and binary lifting — builds breadth-first order, assigns child bits, and fills jump pointers up to level `9`.

```nim
  order[0] = 1
  parentCity[1] = 0
  depth[1] = 0
  var queueTail = 1
  var queueHead = 0
  while queueHead < queueTail:
    let currentCity = int(order[queueHead])
    inc queueHead
    var nextBit: int8 = 0
    var edgeIdx = int(treeHead[currentCity])
    while edgeIdx != -1:
      let neighborCity = int(treeTo[edgeIdx])
      if neighborCity != int(parentCity[currentCity]):
        parentCity[neighborCity] = int32(currentCity)
        jumpParent[neighborCity] = int32(currentCity)
        depth[neighborCity] = depth[currentCity] + 1
        childBit[neighborCity] = nextBit
        inc nextBit
        order[queueTail] = int32(neighborCity)
        inc queueTail
      edgeIdx = int(treeNext[edgeIdx])
    childCount[currentCity] = nextBit

  for level in 1..<maxJumpLevels:
    let prevOffset = (level - 1) * stride
    let currOffset = level * stride
    for cityIdx in 1..cityCount:
      let midCity = int(jumpParent[prevOffset + cityIdx])
      jumpParent[currOffset + cityIdx] = jumpParent[prevOffset + midCity]
```

Iterative breadth-first order avoids recursion completely, even on a path of 1000 cities. The flat `dpValues` array stores every city's bitmask table in one contiguous slice.

Parity filter and LCA grouping — drops even-cycle candidates and attaches odd-cycle candidates to their lowest common ancestor.

```nim
  for candIdx in 0..<unpavedCount:
    let cityA = int(unpavedFrom[candIdx])
    let cityB = int(unpavedTo[candIdx])
    if (int(depth[cityA]) and 1) != (int(depth[cityB]) and 1):
      continue
    var liftA = cityA
    var liftB = cityB
    if depth[liftA] < depth[liftB]:
      let swapCity = liftA
      liftA = liftB
      liftB = swapCity
    var depthGap = int(depth[liftA] - depth[liftB])
    var bitLevel = 0
    while depthGap > 0:
      if (depthGap and 1) != 0:
        liftA = int(jumpParent[bitLevel * stride + liftA])
      depthGap = depthGap shr 1
      inc bitLevel
    if liftA != liftB:
      for level in countdown(maxJumpLevels - 1, 0):
        let nextA = int(jumpParent[level * stride + liftA])
        let nextB = int(jumpParent[level * stride + liftB])
        if nextA != nextB:
          liftA = nextA
          liftB = nextB
      liftA = int(parentCity[liftA])
    lcaNext[candIdx] = lcaHead[liftA]
    lcaHead[liftA] = int32(candIdx)
```

Binary lifting finds each LCA in at most 10 jumps. Even-cycle roads stay in `totalUnpavedCost` and never enter the DP.

Base mask fill — computes every excluded-child sum in one pass per child bit.

```nim
    dpValues[baseOffset] = childSum
    for bitIdx in 0..<numChildren:
      let bitMask = 1 shl bitIdx
      let subValue = bitWeight[bitIdx]
      for prevMask in 0..<bitMask:
        dpValues[baseOffset + prevMask + bitMask] = dpValues[baseOffset + prevMask] - subValue
```

Each iteration doubles the filled prefix of masks in `O(2^d)` total operations, with no inner bit scan.

Submask transition — applies the best candidate for each distinct one-bit or two-bit `usedMask` to disjoint submasks.

```nim
    let fullMask = (1 shl numChildren) - 1
    for activeIdx in 0..<activeCount:
      let usedMask = activeMasks[activeIdx]
      let edgeValue = activeVals[activeIdx]
      let allowedMask = fullMask xor usedMask
      var subMask = allowedMask
      while true:
        let candidateValue = edgeValue + dpValues[baseOffset + (subMask or usedMask)]
        if candidateValue > dpValues[baseOffset + subMask]:
          dpValues[baseOffset + subMask] = candidateValue
        if subMask == 0:
          break
        subMask = (subMask - 1) and allowedMask
```

Because `subMask` and `subMask or usedMask` never overlap, reading and writing happen on disjoint entries. Keeping only the strongest edge per `usedMask` caps transitions at 55 masks per city.

Buffered output — writes the final answer through a 256 KiB output buffer and flushes at exit.

```nim
  let minimumBlockCost = totalUnpavedCost - dpValues[int(dpOffset[1])]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($minimumBlockCost)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

One block write handles the output with zero per-item flush overhead.

## Complexity

Let `N` be the number of cities, `M` be the number of roads, and `d <= 10` be the maximum tree child count. The table summarizes time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and graph build | `O(N + M)` | `O(N + M)` |
| Tree rooting and binary lifting | `O(N log N)` | `O(N log N)` |
| Parity filter and LCA grouping | `O(M log N)` | `O(M)` |
| Bottom-up path gains and bitmask DP | `O(M * N + N * d^2 * 2^d)` worst-case | `O(sum 2^d_u)` |
| **Total** | **`O(M * N + sum d_u^2 * 2^(d_u - 2))`** | **`O(N log N + M + sum 2^d_u)`** |

In a tree where degrees sum to `2N - 2` and `d_u <= 10`, at most `111` cities hold `9` children, so `sum 2^d_u` stays under `60000` integers (about 240 KB). Checking all subsets of unpaved roads directly would instead take `O(2^(M - N))` time, which is intractable for `M - N = 4001`.

The tight degree cap turns an NP-hard general cycle packing problem into a small, cache-friendly tree DP.
