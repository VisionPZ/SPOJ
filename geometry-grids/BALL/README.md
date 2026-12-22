# BALL — The Ball (SPOJ)

https://www.spoj.com/problems/BALL/

## Problem

Horizontal conveyor belts sit above the ground at given heights and x-intervals, and no two belts touch or overlap. For each dropped ball, choose a direction (left or right) for every belt so the ball visits as many belts as possible.

Input starts with `N`, the belt count. The next `N` lines give `X1`, `X2`, and `Y` for each belt covering unit squares `X1` through `X2` at height `Y`. Then `Q` follows, with `Q` lines giving one drop coordinate each.

Output `Q` lines. Each line holds the maximum count of belts visited by that ball.

The table lists the problem bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Belts `N` | `1 <= N <= 100000` |
| Queries `Q` | `1 <= Q <= 100000` |
| Belt coordinates `X1, X2, Y` | `0 < X1 <= X2 < 10^9`, `0 < Y < 10^9` |
| Drop coordinate | integer `< 10^9` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All coordinates fit in signed 32-bit integers, and each answer stays between `0` and `N`.

Sample input:

```text
3
1 4 3
5 7 2
2 4 1
4
1
4
5
6
```

Sample output:

```text
3
3
2
2
```

## Idea

Think of painting horizontal stripes onto a wall from the floor upward so higher stripes cover lower ones. A ball falling straight down always hits the newest stripe painted at its x-coordinate.

Sort belts by ascending height `Y` and compress all query x-coordinates. An iterative segment tree (a flat binary array over ranges) stores the largest belt rank on each node.

Each equal-height group runs two passes. Pass one queries `X1 - 1` and `X2 + 1` to compute `bestFromBelt`. Pass two paints the group spans onto the tree.

Scanning all lower belts for every drop takes `O(N^2)` steps, which fails at `N = 100000`. The compressed tree answers each drop in `O(log (N + Q))` steps.

## Why It Works

1. A ball leaving a belt moves strictly downward in `Y`, so the belt transitions form a directed acyclic graph (no cycle exists).
2. Each belt has at most two outgoing drops (`X1 - 1` and `X2 + 1`), and directions are chosen independently per query, so every belt has one fixed optimal score.
3. Because belts are sorted by ascending height, any belt inserted strictly earlier has smaller `Y`, and the largest rank along a leaf-to-root path is the highest belt below.
4. Querying every belt in an equal-height group before painting any belt in that group enforces strictly smaller `Y` on both drops.
5. Only coordinates in `{X1 - 1, X2 + 1}` and in-range query points enter `coordPoints`, so the compressed tree holds at most `2 * N + Q` leaves.
6. Any query coordinate `<= 0` or `>= 10^9` falls outside every belt range and prints `0` without querying the tree.

The table maps each recurrence term to its meaning.

| Term | Meaning |
| :--- | :--- |
| `beltRank` | 1-based position of a belt after sorting by ascending `Y` |
| `leftHit` | highest strictly lower belt covering `X1 - 1`, or `0` |
| `rightHit` | highest strictly lower belt covering `X2 + 1`, or `0` |
| `bestFromBelt[0]` | `0`, representing a fall straight to the ground |
| `bestFromBelt[beltRank]` | `1 + max(bestFromBelt[leftHit], bestFromBelt[rightHit])` |

Once the tree stores every belt, each query reads `bestFromBelt[hitBelt]` for the top belt at its drop column.

The table traces sample 1 from lowest belt to highest belt.

| Step | Belt `[X1, X2]` at `Y` | Left drop -> rank (score) | Right drop -> rank (score) | `bestFromBelt` |
| :--- | :--- | :--- | :--- | :--- |
| `rank = 1` | `[2, 4]` at `1` | `1 -> 0 (0)` | `5 -> 0 (0)` | `1` |
| `rank = 2` | `[5, 7]` at `2` | `4 -> 1 (1)` | `8 -> 0 (0)` | `2` |
| `rank = 3` | `[1, 4]` at `3` | `0 -> 0 (0)` | `5 -> 2 (2)` | `3` |

Drops at `x = 1` and `x = 4` score `3`. Drops at `x = 5` and `x = 6` score `2`.

## Code

The reader pulls stdin into one string in `64 KiB` chunks to avoid per-line allocations.

```nim
proc readAllStdin(): string =
  result = newStringOfCap(1 shl 20)
  var readBuf = newString(readChunkBytes)
  while true:
    let gotBytes = stdin.readBuffer(addr readBuf[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + gotBytes)
    copyMem(addr result[prevLen], addr readBuf[0], gotBytes)
```

The scanner skips ASCII whitespace, handles an optional minus sign, and reads base-10 digits in `O(input bytes)` time.

```nim
proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < inputLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value
```

Three 10-bit radix passes sort all coordinate values below `2^30` in linear time with zero worst-case slowdown.

```nim
proc radixSortValues(values: var seq[int32], count: int) =
  if count <= 1:
    return
  var scratch = newSeq[int32](count)
  var bucketOffset = newSeq[int](radixSize)
  var shift = 0
  while shift < 30:
    for i in 0 ..< radixSize:
      bucketOffset[i] = 0
    for i in 0 ..< count:
      let key = (int(values[i]) shr shift) and radixMask
      inc bucketOffset[key]
    var runningSum = 0
    for i in 0 ..< radixSize:
      let freq = bucketOffset[i]
      bucketOffset[i] = runningSum
      runningSum += freq
    for i in 0 ..< count:
      let currentValue = values[i]
      let key = (int(currentValue) shr shift) and radixMask
      let destIdx = bucketOffset[key]
      scratch[destIdx] = currentValue
      bucketOffset[key] = destIdx + 1
    swap(values, scratch)
    shift += radixBits
```

The first inner loop queries both edge drops for every belt at `currentHeight` before any belt in that group updates the tree.

```nim
    for posIdx in groupStart ..< groupEnd:
      let beltIdx = beltOrder[posIdx]
      let leftDropIdx = lowerBound(coordPoints, uniqueCount, beltLeft[beltIdx] - 1'i32)
      var leftHit = 0'i32
      var nodeIdx = leftDropIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > leftHit:
          leftHit = storedBelt
        nodeIdx = nodeIdx shr 1

      let rightDropIdx = lowerBound(coordPoints, uniqueCount, beltRight[beltIdx] + 1'i32)
      var rightHit = 0'i32
      nodeIdx = rightDropIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > rightHit:
          rightHit = storedBelt
        nodeIdx = nodeIdx shr 1

      let leftScore = bestFromBelt[leftHit]
      let rightScore = bestFromBelt[rightHit]
      if leftScore >= rightScore:
        bestFromBelt[posIdx + 1] = leftScore + 1'i32
      else:
        bestFromBelt[posIdx + 1] = rightScore + 1'i32
```

The second inner loop paints each belt rank onto the covering segment tree nodes in `O(log uniqueCount)` time without lazy tags.

```nim
    for posIdx in groupStart ..< groupEnd:
      let beltIdx = beltOrder[posIdx]
      let leftCoordIdx = lowerBound(coordPoints, uniqueCount, beltLeft[beltIdx])
      let rightCoordIdx = upperBound(coordPoints, uniqueCount, beltRight[beltIdx]) - 1
      if leftCoordIdx <= rightCoordIdx:
        let beltRank = int32(posIdx + 1)
        var leftNode = leftCoordIdx + treeBase
        var rightNode = rightCoordIdx + treeBase
        while leftNode <= rightNode:
          if (leftNode and 1) == 1:
            treeNodes[leftNode] = beltRank
            inc leftNode
          if (rightNode and 1) == 0:
            treeNodes[rightNode] = beltRank
            dec rightNode
          leftNode = leftNode shr 1
          rightNode = rightNode shr 1
```

Each query walks from leaf to root when inside `(0, 10^9)` and flushes `outputBuffer` in `256 KiB` blocks.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for i in 0 ..< queryCount:
    let dropX = queryX[i]
    var answerValue = 0'i32
    if dropX > 0 and dropX < int(maxCoordLimit):
      let pointIdx = lowerBound(coordPoints, uniqueCount, int32(dropX))
      var hitBelt = 0'i32
      var nodeIdx = pointIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > hitBelt:
          hitBelt = storedBelt
        nodeIdx = nodeIdx shr 1
      answerValue = bestFromBelt[hitBelt]
    outputBuffer.add $answerValue
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

## Complexity

Let `M = 2 * N + Q` be the maximum count of compressed x-coordinates. The table breaks down time and space across all phases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and scan | `O(input bytes)` | `O(input bytes + N + Q)` |
| Radix sort `coordPoints` and `beltOrder` | `O(M + N)` | `O(M + N)` |
| Height-grouped DP and tree updates | `O(N log M)` | `O(M + N)` |
| Answering queries and buffered write | `O(Q log M)` | `O(flushBlockBytes)` |
| **Total** | **`O((N + Q) log (N + Q))`** | **`O(N + Q)`** |

Linear scanning per drop needs `O(N * (N + Q))` time, whereas the compressed rank tree scales logarithmically with `N + Q`.
