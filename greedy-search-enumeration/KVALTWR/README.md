# KVALTWR — Bob and his towers (SPOJ)

https://www.spoj.com/problems/KVALTWR/

## Problem

You have a row of block piles with given heights and several threshold queries `k`. Each move shifts one top block from a pile strictly taller than `k` to an adjacent pile. For each `k`, find the longest contiguous run of piles with height at least `k`.

Input gives two integers `n` and `m`, then `n` pile heights `x1..xn`, then `m` thresholds `k1..km`. Output prints `m` space-separated integers, one maximum run length per threshold.

The table below lists the input bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Piles `n` | `1 <= n <= 1,000,000` |
| Queries `m` | `1 <= m <= 50` |
| Heights `xi` and thresholds `ki` | `1 <= xi, ki <= 1,000,000,000` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source size limit | `50000 bytes` |

All queries share the same initial pile heights and never modify them across requests.

Sample input:

```text
5 6
1 2 1 1 5
1 2 3 4 5 6
```

Sample output:

```text
5 5 2 1 1 0
```

## Idea

The goal is the longest subarray whose average height is at least `k`. Think of leveling shelves where extra paint from tall cans fills shorter cans beside them.

Subtract `k` from each height to seek the widest pair with `P[r] >= P[l]`. Here `P[i] = B[i] - k * i` and `B` holds cumulative heights.

The program splits `B` into blocks of `32` points and builds each block's lower and upper convex hulls (tight rubber bands around the points) once. Sorting queries by increasing `k` lets one pointer per block sweep each hull. Those pointers track every block minimum and maximum in amortized `O(1)` time per query.

An interval-overlap merge pairs prefix-minimum blocks with suffix-maximum blocks whose value ranges intersect. It skips almost every block pair before scanning inside a block. Checking every `(l, r)` pair takes `O(m * n^2)`, and a plain linear stack pass touches all `n` piles on every query.

Each query shrinks to a short walk over `n / 32` blocks plus a tight local scan on overlapping boundary blocks.

## Why It Works

1. A pile that ever loses a block had height at least `k + 1`, so its height never falls below `k`.
2. Any run `[l, r]` of height at least `k` expands to a maximal participating segment `[L, R]`. No net blocks enter `[L, R]`, so `sum(x[i] - k) >= 0`.
3. Conversely, suppose `sum(x[i] - k) >= 0` on `[L, R]`. Pushing blocks from a pile above `k` toward the nearest pile below `k` clears every deficit inside `[L, R]`.
4. Writing `B[0] = 0` and `B[i] = x1 + ... + xi`, the condition `sum(x[L..R] - k) >= 0` equals `P[R] >= P[L - 1]`, where `P[i] = B[i] - k * i`.
5. Minimizing `B[i] - k * i` touches the lower hull and shifts right as `k` grows. Maximizing touches the upper hull and shifts left.
6. Only prefix-minimum blocks and suffix-maximum blocks can hold an optimal endpoint. A pair `(b1, b2)` improves on neighbors only when `(minP[b1], prevMin)` and `(nextMax, maxP[b2])` overlap.
7. Pass 1 computes `maxIdx[b2] - minIdx[b1]` over overlapping blocks first, so Pass 2 skips every pair whose maximum span `rightEnd - leftStart` cannot beat `bestLength`.

The table below lists each term used in the proof and code.

| Term | Formula | Role |
| --- | --- | --- |
| `prefixSums[i]` | `sum(x[1..i])` | Cumulative pile heights, independent of `k` |
| `P[i]` | `prefixSums[i] - k * i` | Shifted prefix sum for threshold `k` |
| Lower hull turn | `(B[p2] - B[p1]) * (i - p2) >= (B[i] - B[p2]) * (p2 - p1)` | Pops points above the bottom hull |
| Upper hull turn | `(B[p2] - B[p1]) * (i - p2) <= (B[i] - B[p2]) * (p2 - p1)` | Pops points below the top hull |
| Overlap condition | `minP[b1] <= maxP[b2]` and `nextMax < prevMin` | Identifies candidate block pairs |

All arithmetic stays in signed 64-bit integers (`int64`). Because `B[i] <= 10^15` and block widths never exceed `32`, every cross product stays below `5 * 10^12`, far under `2^63 - 1`.

The script-generated table below traces the sample heights `[1, 2, 1, 1, 5]`, whose cumulative sums are `B = [0, 1, 3, 4, 5, 10]`.

| `k` | `P[0..5]` | Prefix-min stack | Best length | Best pile range |
| --- | --- | --- | --- | --- |
| `1` | `[0, 0, 1, 1, 1, 5]` | `[0]` | `5` | `[1..5]` |
| `2` | `[0, -1, -1, -2, -3, 0]` | `[0, 1, 3, 4]` | `5` | `[1..5]` |
| `3` | `[0, -2, -3, -5, -7, -5]` | `[0, 1, 2, 3, 4]` | `2` | `[4..5]` |
| `4` | `[0, -3, -5, -8, -11, -10]` | `[0, 1, 2, 3, 4]` | `1` | `[5..5]` |
| `5` | `[0, -4, -7, -11, -15, -15]` | `[0, 1, 2, 3, 4]` | `1` | `[5..5]` |
| `6` | `[0, -5, -9, -14, -19, -20]` | `[0, 1, 2, 3, 4, 5]` | `0` | none |

Every row matches the sample output `5 5 2 1 1 0`.

## Code

Bulk input reader and integer scanner load stdin once and parse integers by byte index without allocating tokens.

```nim
proc readAllStdin(): string =
  var readChunk = newString(flushBlockBytes)
  var writePos = 0
  result = newStringOfCap(1 shl 24)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], flushBlockBytes)
    if bytesRead <= 0:
      break
    result.setLen(writePos + bytesRead)
    copyMem(addr result[writePos], addr readChunk[0], bytesRead)
    writePos += bytesRead

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < zeroChar or inputData[scanPos] > nineChar):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= zeroChar and inputData[scanPos] <= nineChar:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value
```

- Cost: one pass over all input bytes, `O(bytes)`.
- `readBuffer` loops until EOF so blank lines, tabs, and `CRLF` endings never break scanning.
- Skipping non-digit bytes is safe because every input integer is positive.

Per-block convex hull construction builds flat `lowerHull` and `upperHull` index arrays across blocks of `blockSize = 32`.

```nim
    let lowerBase = lowerLen
    for pointIndex in startIndex .. endIndex:
      while lowerLen - lowerBase >= 2:
        let prevPoint = int(lowerHull[lowerLen - 2])
        let lastPoint = int(lowerHull[lowerLen - 1])
        if (prefixSums[lastPoint] - prefixSums[prevPoint]) * int64(pointIndex - lastPoint) >=
           (prefixSums[pointIndex] - prefixSums[lastPoint]) * int64(lastPoint - prevPoint):
          dec lowerLen
        else:
          break
      lowerHull[lowerLen] = int32(pointIndex)
      inc lowerLen
    lowerEnd[blockIndex] = int32(lowerLen - 1)
    lowerCursor[blockIndex] = int32(lowerBase)
```

- Cost: `O(n)` total across all blocks because each point enters and leaves a hull at most once.
- Using `>=` drops collinear middle points so tie-breaking favors the leftmost minimum index.
- All values stay in `int64` to avoid floating-point rounding and overflow.

Monotone hull tangent query advances `lowPtr` right on `lowerHull` and `highPtr` left on `upperHull` for each sorted query threshold.

```nim
        var lowPtr = int(lowerCursor[blockIndex])
        let lowLimit = int(lowerEnd[blockIndex])
        while lowPtr < lowLimit:
          let currPoint = int(lowerHull[lowPtr])
          let nextPoint = int(lowerHull[lowPtr + 1])
          if prefixSums[nextPoint] - prefixSums[currPoint] < threshold * int64(nextPoint - currPoint):
            inc lowPtr
          else:
            break
        lowerCursor[blockIndex] = int32(lowPtr)
        let minIndex = int(lowerHull[lowPtr])
        blockMinPos[blockIndex] = int32(minIndex)
        blockMinValue[blockIndex] = prefixSums[minIndex] - threshold * int64(minIndex)
```

- Cost: `O(n / B)` per query plus `O(n)` total pointer advances across all sorted queries.
- Strict `<` keeps the leftmost index on ties for `lowerHull`, and the matching upper loop keeps the rightmost index on ties.
- Trivial queries where `threshold <= minHeight`, `runningSum >= threshold * pileCount`, or `threshold > maxHeight` skip this loop.

Interval-overlap merge pairs prefix-minimum blocks with suffix-maximum blocks whose value intervals intersect.

```nim
      var leftCursor = 0
      var rightCursor = rightCount - 1
      while leftCursor < leftCount and rightCursor >= 0:
        let nextMax = if rightCursor == 0: low(int64) else: rightValueList[rightCursor - 1]
        let prevMin = if leftCursor == 0: high(int64) else: leftValueList[leftCursor - 1]
        if leftValueList[leftCursor] > rightValueList[rightCursor]:
          inc leftCursor
        elif nextMax >= prevMin:
          dec rightCursor
        else:
          let leftBlock = int(leftBlockList[leftCursor])
          let rightBlock = int(rightBlockList[rightCursor])
          if leftBlock <= rightBlock:
            let candidateLength = int(blockMaxPos[rightBlock]) - int(blockMinPos[leftBlock])
            if candidateLength > bestLength:
              bestLength = candidateLength
          if leftValueList[leftCursor] > nextMax:
            inc leftCursor
          else:
            dec rightCursor
```

- Cost: `O(leftCount + rightCount) <= O(n / B)` per query.
- Advancing the interval with the larger lower endpoint visits every overlapping pair without missing any match.
- Running this pass first tightens `bestLength` so Pass 2 skips non-improving block pairs.

Local block-pair scan inspects only pairs where `rightEnd - leftStart > bestLength`.

```nim
            let rightMaxLimit = rightValueList[rightCursor]
            var currentMin = prevMin
            var leftStackLen = 0
            for leftIndex in leftStart .. maxLeftIndex:
              let leftValue = prefixSums[leftIndex] - threshold * int64(leftIndex)
              if leftValue < currentMin:
                currentMin = leftValue
                if leftValue <= rightMaxLimit:
                  leftStackIdx[leftStackLen] = int32(leftIndex)
                  leftStackVal[leftStackLen] = leftValue
                  inc leftStackLen
```

- Cost: `O(B)` per checked block pair, and at most `2` pairs survive the span filter per block.
- Clamping `maxLeftIndex` to `blockMinPos[leftBlock]` stops the scan at the block minimum.
- Filtering by `leftValue <= rightMaxLimit` drops left points no element in `rightBlock` can reach.

Buffered output collects all `m` answers in `outputBuffer` and flushes in `256 KiB` blocks.

```nim
var outputBuffer = newStringOfCap(flushBlockBytes)
for queryIndex in 0 ..< queryCount:
  if queryIndex > 0:
    outputBuffer.add ' '
  outputBuffer.add $queryAnswers[queryIndex]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
outputBuffer.add '\n'
if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

- Cost: `O(m)` total with at most one write call per `flushBlockBytes`.
- Reusing `outputBuffer` via `setLen 0` avoids repeated heap allocations.
- The final check ensures the trailing newline is always flushed.

## Complexity

Block queries take `O(n + m log m + m * n / B)` time with `O(n)` memory. The rare worst-case local scan takes `O(m * n)` time.

The table below lists time and space per phase for block size `B = 32`.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Cumulative sums `prefixSums` | `O(n)` | `O(n)` |
| Build block hulls (once) | `O(n)` | `O(n)` |
| Sort queries | `O(m log m)` | `O(m)` |
| Hull pointers and overlap merge | `O(n + m * n / B)` | `O(n / B)` |
| Pass 2 local block scans | `O(n)` per query worst case | `O(B)` |
| Output formatting | `O(m)` | `O(1)` buffer (`256 KiB`) |
| **Total** | **`O(n + m log m + m * n / B)` typical, `O(m * n)` worst** | **`O(n)`** |

A naive `O(m * n^2)` check performs roughly `5 * 10^13` steps at max bounds. It misses the `100 ms` limit by orders of magnitude.

With block hulls, monotone pointers, and interval pruning, every non-trivial query resolves in a fast block pass instead of full array scans.
