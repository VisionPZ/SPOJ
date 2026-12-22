# LCS3 — Long Common Subsequence (SPOJ)

<https://www.spoj.com/problems/LCS3/>

## Problem

Given one main sequence and up to 5000 queries of length at most 5, find the longest common subsequence (LCS) for each query. When two LCS answers share the maximum length, output the lexicographically smallest sequence by numeric value.

Input starts with `N`, followed by `N` integers from `0` to `10000` across one or more lines. Next comes `Q`, followed by `Q` query lines, each starting with `M` and `M` integers from `0` to `10000`. Output prints the LCS length and its elements separated by single spaces, or `0` alone when no element matches.

The bounds from the statement:

| Item | Bound |
|---|---|
| Main sequence length `N` | `1 <= N <= 1000000` |
| Value range | `0 <= value <= 10000` |
| Queries `Q` | `1 <= Q <= 5000` |
| Query length `M` | `0 <= M <= 5` |
| Judge time limit | `1000 ms` |
| Source cap | `50000 B` |

The tiny query length `M <= 5` drives the whole design.

The sample case:

```
10
5 1 4 3 2 6 5 5 0 7
5
1 5
1 10
4 5 0 4 7
5 4 1 2 3 5
5 2 6 5 0 7
```

```
1 5
0
3 5 0 7
3 1 2 5
5 2 6 5 0 7
```

## Idea

Group every index of the main sequence by its number, like a book index listing every page where each word appears. A query of length at most 5 has at most 32 subsequences (in-order subsets), so bitmask dynamic programming (DP) checks them all. Store the earliest ending index `endPos[mask]` in the main sequence for each subset, found by one binary search per subset.

Classic two-sequence LCS scans all `N` main elements for every query, costing billions of steps. Precomputing sorted position lists cuts each query to at most 31 binary searches.

## Why It Works

Four facts guarantee exact answers.

1. The main sequence values stay in `0..10000`, so flat offset arrays store all `N` positions in sorted order without hashing or sorting.
2. Empty subset `mask = 0` ends at `-1`, right before index `0`, so any first matched element can start at index `0` or later.
3. For any non-empty subset `mask`, remove its rightmost chosen index `lastIdx` to form `prevMask`. The earliest match for `mask` is the smallest index of `queryValues[lastIdx]` strictly after `endPos[prevMask]`.
4. Comparing every reachable subset by length first and numeric element order second breaks every tie correctly, including cases like `2 < 10`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `startOffset[v] .. startOffset[v + 1]` | Half-open slice of `positions` holding all indices of value `v` |
| `highBitIndex[mask]` | Position of the rightmost set bit in `mask` |
| `prevMask` | `mask xor (1 shl lastIdx)`, the prefix subset before `lastIdx` |
| `endPos[mask]` | Smallest ending index in the main sequence, or `mainLen32` when unreachable |
| `bitCount[mask]` | Number of elements chosen in `mask` |

Every mask depends only on a strictly smaller mask, so one ascending loop fills `endPos`.

A script-traced worked example from the third sample query:

```
Main sequence: [5, 1, 4, 3, 2, 6, 5, 5, 0, 7]
Query sequence: [5, 0, 4, 7]
Positions of query values:
  0: [8]
  4: [2]
  5: [0, 6, 7]
  7: [9]
Subsequence table (mask | subsequence | endPos):
  0001 | [5] | 0
  0010 | [0] | 8
  0011 | [5, 0] | 8
  0100 | [4] | 2
  0101 | [5, 4] | 2
  1000 | [7] | 9
  1001 | [5, 7] | 9
  1010 | [0, 7] | 9
  1011 | [5, 0, 7] | 9
  1100 | [4, 7] | 9
  1101 | [5, 4, 7] | 9
Best LCS: length 3, values [5, 0, 7]
```

Subsets `1011` (`[5, 0, 7]`) and `1101` (`[5, 4, 7]`) tie at length 3, and numeric comparison picks `[5, 0, 7]`.

## Code

**Binary search helper.** `findNextPos` returns the smallest main index strictly greater than `afterPos`, or `mainLen` when none exists.

```nim
proc findNextPos(positions: seq[int32], loIdx: int, hiIdx: int, afterPos: int32, mainLen: int32): int32 =
  if loIdx >= hiIdx or positions[hiIdx - 1] <= afterPos:
    return mainLen
  var leftIdx = loIdx
  var rightIdx = hiIdx - 1
  while leftIdx < rightIdx:
    let midIdx = (leftIdx + rightIdx) shr 1
    if positions[midIdx] > afterPos:
      rightIdx = midIdx
    else:
      leftIdx = midIdx + 1
  positions[leftIdx]
```

The guard skips the loop whenever the value is absent or its last copy is already at or before `afterPos`. Each call runs in `O(log N)` steps with no extra memory.

**Index construction.** Two linear passes count each value and scatter every main index into sorted slices inside `positions`.

```nim
  var mainValues = newSeq[int32](mainLen)
  var countPerValue: array[valueRange, int32]
  for idx in 0 ..< mainLen:
    let elemVal = int32(nextInt(inputData, scanPos))
    mainValues[idx] = elemVal
    inc countPerValue[elemVal]

  var startOffset: array[valueRange + 1, int32]
  var writeCursor: array[valueRange, int32]
  var runningOffset: int32 = 0
  for valueIdx in 0 .. maxValue:
    startOffset[valueIdx] = runningOffset
    writeCursor[valueIdx] = runningOffset
    runningOffset += countPerValue[valueIdx]
  startOffset[valueRange] = runningOffset

  var positions = newSeq[int32](mainLen)
  for idx in 0 ..< mainLen:
    let elemVal = mainValues[idx]
    let slotIdx = writeCursor[elemVal]
    positions[slotIdx] = int32(idx)
    writeCursor[elemVal] = slotIdx + 1
```

Scanning `mainValues` forward appends indices in strictly increasing order per value. This avoids sorting and costs `O(N + V)` time for `V = 10001`.

**Query bitmask DP.** Each query evaluates all `2^M - 1` non-empty subsets and retains the longest, lexicographically smallest match.

```nim
    for mask in 1 ..< maskLimit:
      let lastIdx = int(highBitIndex[mask])
      let prevMask = mask xor (1 shl lastIdx)
      let prevPos = endPos[prevMask]
      var nextPos = mainLen32
      if prevPos < mainLen32:
        let targetVal = int(queryValues[lastIdx])
        nextPos = findNextPos(
          positions,
          int(startOffset[targetVal]),
          int(startOffset[targetVal + 1]),
          prevPos,
          mainLen32
        )
      endPos[mask] = nextPos
      if nextPos < mainLen32:
        let subLen = int(bitCount[mask])
        if subLen >= bestLen:
          var candLen = 0
          for bitIdx in 0 ..< queryLen:
            if (mask and (1 shl bitIdx)) != 0:
              candSeq[candLen] = queryValues[bitIdx]
              inc candLen
          var isBetter = subLen > bestLen
          if not isBetter:
            for posIdx in 0 ..< subLen:
              if candSeq[posIdx] != bestSeq[posIdx]:
                isBetter = candSeq[posIdx] < bestSeq[posIdx]
                break
          if isBetter:
            bestLen = subLen
            for posIdx in 0 ..< subLen:
              bestSeq[posIdx] = candSeq[posIdx]
```

Setting `endPos[mask] = mainLen32` stops invalid prefixes from propagating to larger subsets. Comparing integer arrays `candSeq` and `bestSeq` prevents string-order bugs on multi-digit values.

## Complexity

The work splits into three linear or logarithmic phases with flat memory layout.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Position index build | `O(N + V)` | `O(N + V)` |
| Query evaluation | `O(Q * 2^M * (log N + M))` | `O(2^M + M)` |
| Output buffering | `O(output bytes)` | `O(block size)` |

Building the index runs once across all queries, and `V = 10001`, `M <= 5` keep the constants small.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(N + V + Q * 2^M * (log N + M))` |
| Space | `O(N + V + input bytes)` |

A classic DP table per query takes `O(Q * N * M)` time, which exceeds `2.5 * 10^10` steps at the limits.
