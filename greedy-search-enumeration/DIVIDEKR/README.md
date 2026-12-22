# DIVIDEKR — Subdivision of the kingdom (SPOJ)

https://www.spoj.com/problems/DIVIDEKR/

## Problem

Given an undirected simple graph with an even number of towns `n` and `m` roads, split the towns into two equal halves.
Every road with endpoints in different halves needs one watchtower.
Find a balanced partition that minimizes the number of crossing roads.

Output one line with the `n / 2` towns in the half that contains town `1`, sorted in increasing order.
If several partitions tie for the minimum cut, any optimal partition is accepted.

| Item | Value |
| --- | --- |
| Towns `n` | Even integer, `2 <= n <= 26` |
| Roads `m` | `0 <= m <= n * (n - 1) / 2` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
6 8
1 2
1 6
2 3
2 5
2 6
3 4
4 5
5 6
```

Sample output:

```
1 2 6
```

## Idea

Town `1` is fixed in the chosen half, so there are at most `C(25, 12) = 5,200,300` balanced partitions.
Split the towns into a left half `L` and a right half `R`, each of size `n / 2`.
Precompute every right-half cut grouped by subset size, then evaluate each fixed left choice in constant time per right subset.

For a fixed subset `A_L` of `L`, each right vertex `v` gets one linear weight `w(v)`.
That weight equals its degree into `L` minus twice its edges into `A_L`.

Split `R` into two small parts of sizes at most `6` and `7`, and fill two tiny subset-sum tables (`lowSums` and `highSums`).
Every candidate partition then takes three array reads, three additions, and one compare.

## Why It Works

1. Partition all edges into three disjoint sets: edges inside `L`, edges inside `R`, and edges between `L` and `R`.
2. Edges inside `L` contribute `cutL(A_L)`, and edges inside `R` contribute `cutR(A_R)`.
3. A cross edge `(u, v)` with `u in L` and `v in R` crosses the partition when exactly one endpoint is chosen.
   Using indicator bits `x_u` and `y_v`, that count is `x_u + y_v - 2 * x_u * y_v`.
4. Summing over all cross edges gives `sum_{u in A_L} degR[u] + sum_{v in A_R} (degL[v] - 2 * |N(v) intersect A_L|)`.
   This separates cleanly into a scalar `baseLeft` plus a linear sum of `weights[v]` over `A_R`.
5. Split `R` into `lowCount = floor(halfCount / 2)` and `highCount = ceil(halfCount / 2)`.
   This computes all right subset sums in `2^lowCount + 2^highCount` additions per `A_L`.
6. Each `RightEntry` packs `lowPart`, `highPart`, and `cutVal` into 4 bytes.
   The full table is at most 32 KB, so the inner loop stays inside L1 cache.
7. Visiting every pair with `|A_L| + |A_R| = halfCount` and `0 in A_L` checks every legal partition exactly once.
   Because `n = 2` sets `lowCount = 0`, `lowSums[0] = 0` handles the smallest case without a special branch.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxHalf = 13
  MaxHalfMasks = 1 shl MaxHalf
  MaxLowMasks = 1 shl (MaxHalf div 2)
  MaxHighMasks = 1 shl (MaxHalf - (MaxHalf div 2))
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18

type
  RightEntry = object
    lowPart: uint8
    highPart: uint8
    cutVal: int16

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  popcntTable: array[MaxHalfMasks, uint8]
  adjLeft: array[MaxHalf, int32]
  adjRight: array[MaxHalf, int32]
  adjLeftFromR: array[MaxHalf, int32]
  degRight: array[MaxHalf, int32]
  degLeftFromR: array[MaxHalf, int32]
  rightCut: array[MaxHalfMasks, int16]
  bucketCounts: array[MaxHalf + 1, int32]
  groupStart: array[MaxHalf + 1, int32]
  groupEnd: array[MaxHalf + 1, int32]
  bucketCursor: array[MaxHalf + 1, int32]
  rightEntries: array[MaxHalfMasks, RightEntry]
  weights: array[MaxHalf, int32]
  lowSums: array[MaxLowMasks, int32]
  highSums: array[MaxHighMasks, int32]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc appendInt(value: int) =
  var digits: array[16, char]
  var count = 0
  var rem = value
  if rem == 0:
    outputBuffer.add('0')
  else:
    while rem > 0:
      let nextRem = rem div 10
      digits[count] = char(ord('0') + (rem - nextRem * 10))
      inc count
      rem = nextRem
    for idx in countdown(count - 1, 0):
      outputBuffer.add(digits[idx])
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc solve() =
  inputData = readAllStdin()
  var vertexCount = 0
  var edgeCount = 0
  if not readNextInt(vertexCount):
    return
  if not readNextInt(edgeCount):
    return
  let halfCount = vertexCount div 2
  let lowCount = halfCount div 2
  let highCount = halfCount - lowCount
  let lowMaskLimit = (1 shl lowCount) - 1
  let halfMaskCount = 1 shl halfCount
  let fullHalfMask = int32(halfMaskCount - 1)
  for edgeIdx in 0 ..< edgeCount:
    var u = 0
    var v = 0
    discard readNextInt(u)
    discard readNextInt(v)
    dec u
    dec v
    if u < halfCount and v < halfCount:
      adjLeft[u] = adjLeft[u] or int32(1 shl v)
      adjLeft[v] = adjLeft[v] or int32(1 shl u)
    elif u >= halfCount and v >= halfCount:
      let ru = u - halfCount
      let rv = v - halfCount
      adjRight[ru] = adjRight[ru] or int32(1 shl rv)
      adjRight[rv] = adjRight[rv] or int32(1 shl ru)
    else:
      var lu = u
      var rv = v
      if lu > rv:
        let tmp = lu
        lu = rv
        rv = tmp
      let rLocal = rv - halfCount
      adjLeftFromR[rLocal] = adjLeftFromR[rLocal] or int32(1 shl lu)
      inc degRight[lu]
      inc degLeftFromR[rLocal]
  popcntTable[0] = 0'u8
  for mask in 1 ..< halfMaskCount:
    popcntTable[mask] = popcntTable[mask shr 1] + uint8(mask and 1)
  for rightMask in 0 ..< halfMaskCount:
    let compRight = fullHalfMask xor int32(rightMask)
    var cutHere = 0'i32
    var scanMask = rightMask
    var bitIdx = 0
    while scanMask != 0:
      if (scanMask and 1) != 0:
        cutHere += int32(popcntTable[int(adjRight[bitIdx] and compRight)])
      scanMask = scanMask shr 1
      inc bitIdx
    rightCut[rightMask] = int16(cutHere)
    inc bucketCounts[int(popcntTable[rightMask])]
  var runningOffset = 0'i32
  for size in 0 .. halfCount:
    groupStart[size] = runningOffset
    bucketCursor[size] = runningOffset
    runningOffset += bucketCounts[size]
    groupEnd[size] = runningOffset
  for rightMask in 0 ..< halfMaskCount:
    let size = int(popcntTable[rightMask])
    let pos = bucketCursor[size]
    rightEntries[pos] = RightEntry(
      lowPart: uint8(rightMask and lowMaskLimit),
      highPart: uint8(rightMask shr lowCount),
      cutVal: rightCut[rightMask]
    )
    inc bucketCursor[size]
  var bestCut = high(int32)
  var bestLeftMask = 1'i32
  var bestRightMask = 0'i32
  let subLeftCount = 1 shl (halfCount - 1)
  for subLeft in 0 ..< subLeftCount:
    let leftMask = int32((subLeft shl 1) or 1)
    let compLeft = fullHalfMask xor leftMask
    var baseLeft = 0'i32
    var scanLeft = int(leftMask)
    var leftIdx = 0
    while scanLeft != 0:
      if (scanLeft and 1) != 0:
        baseLeft += int32(popcntTable[int(adjLeft[leftIdx] and compLeft)]) + degRight[leftIdx]
      scanLeft = scanLeft shr 1
      inc leftIdx
    for rightIdx in 0 ..< halfCount:
      let shared = int32(popcntTable[int(adjLeftFromR[rightIdx] and leftMask)])
      weights[rightIdx] = degLeftFromR[rightIdx] - (shared shl 1)
    lowSums[0] = 0'i32
    for bitIdx in 0 ..< lowCount:
      let bitVal = 1 shl bitIdx
      let wVal = weights[bitIdx]
      for m in 0 ..< bitVal:
        lowSums[m or bitVal] = lowSums[m] + wVal
    highSums[0] = 0'i32
    for bitIdx in 0 ..< highCount:
      let bitVal = 1 shl bitIdx
      let wVal = weights[lowCount + bitIdx]
      for m in 0 ..< bitVal:
        highSums[m or bitVal] = highSums[m] + wVal
    let needRight = halfCount - int(popcntTable[int(leftMask)])
    let startIdx = groupStart[needRight]
    let stopIdx = groupEnd[needRight]
    for idx in startIdx ..< stopIdx:
      let entry = rightEntries[idx]
      let total = baseLeft + int32(entry.cutVal) + lowSums[int(entry.lowPart)] + highSums[int(entry.highPart)]
      if total < bestCut:
        bestCut = total
        bestLeftMask = leftMask
        bestRightMask = int32(entry.lowPart) or (int32(entry.highPart) shl lowCount)
  let bestFullMask = bestLeftMask or (bestRightMask shl halfCount)
  var firstOut = true
  for vertexIdx in 0 ..< vertexCount:
    if (bestFullMask and int32(1 shl vertexIdx)) != 0:
      if not firstOut:
        outputBuffer.add(' ')
      firstOut = false
      appendInt(vertexIdx + 1)
  outputBuffer.add('\n')
  flushOutput()

solve()
```

## Complexity

Let `k = n / 2 <= 13`.

- Time: `O(C(n - 1, k - 1) + 2^(k - 1) * (k + 2^floor(k / 2) + 2^ceil(k / 2)))`.
  For `n = 26`, this evaluates exactly `5,200,300` partitions plus `0.8M` tiny table updates.
- Space: `O(2^k)` for `popcntTable`, `rightCut`, and `rightEntries`, which stays under 1 MB.
