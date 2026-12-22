# HERBICID — Herbicide (SPOJ)

Problem URL: https://www.spoj.com/problems/HERBICID/

## Problem

A courtyard holds `N` weeds at unique integer points. You receive `M` simple polygons whose vertices are weed indices.

Count how many weeds lie inside or on the boundary of each polygon. A weed may count in more than one polygon.

### Input

- Line 1 holds integer `T`, the number of test cases.
- Each case starts with `N`, followed by `N` lines of integer pairs `(Xi, Yi)`.
- The next line holds `M`, followed by `M` polygon descriptions.
- Each polygon lists vertex count `Si` and `Si` 1-based weed indices in clockwise or counter-clockwise order.

### Output

For each test case, print `Case #k:` on its own line. Follow it with `M` lines, each holding one weed count.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `T <= 100` |
| Weeds `N` | `N <= 1000` |
| Polygons `M` | `M <= 1000` |
| Polygon vertices `Si` | `3 <= Si <= N` |
| Coordinates `Xi, Yi` | `-10000 <= Xi, Yi <= 10000` |
| Time limit | `7000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All coordinates within a test case are unique.

### Sample

Input:

```text
1
6
1 1
3 2
2 3
1 -1
-1 -2
-1 1
3
3 5 4 3
3 1 5 6
5 5 4 2 3 6
```

Output:

```text
Case #1:
4
3
6
```

## Idea

Testing every weed against every polygon edge takes `O(N * sum Si)` per case, which is too slow for large input. Because every polygon vertex comes from the fixed set of `N` weeds, each undirected edge appears as a reusable query unit.

Sort the weeds by `(x, y)`. For each weed `lo` on the left of a polygon edge, sweep all weeds to its right by increasing slope `dy / dx`.

A 16-word `uint64` bitset tracks which weeds have strictly smaller slope. Summing popcounts up to `xStart[hi]` counts every weed strictly below edge `(lo, hi)` with `x` in `(x[lo], x[hi])`.

Each row is built once on first demand using a generation stamp. Each polygon then sums signed edge contributions and adjusts for boundary weeds in `O(Si)` time.

## Why It Works

1. Reversing a polygon with negative signed area makes every polygon counter-clockwise (`signedArea2 > 0`).
2. Shift each weed `w` by an infinitesimal vector `d = (1, eps)` with `0 < eps << 1`.
3. Cast a vertical ray upward from `p(w) = (x[w] + delta, y[w] + eps)` with `0 < eps << delta << 1`.
4. A non-vertical edge `(lo, hi)` with `x[lo] < x[hi]` crosses `x = x[w] + delta` if and only if `x[lo] <= x[w] < x[hi]`.
5. The edge lies above `p(w)` when `cross(lo, hi, w) < 0`, or when `cross(lo, hi, w) == 0` and `y[hi] > y[lo]`.
6. Subtracting left-to-right edges and adding right-to-left edges gives `1` when `p(w)` is inside and `0` when outside.
7. A weed `w` strictly on directed edge `u -> v` already counted `1` when `d` points left of `v - u`.
8. Define `halfPlane(dx, dy) = 1` when `dy < 0` or `(dy == 0 and dx > 0)`, and `0` otherwise.
9. Combining the signed edge count with the missing on-edge weeds cancels `onEdgeCount` on left-to-right edges and adds it on right-to-left edges.
10. Vertex `mid` already counted `1` when `d` lies inside the counter-clockwise wedge from `fwd - mid` to `back - mid`.
11. Because `|dx|, |dy| <= 20000`, distinct slopes differ by at least `1 / 4e8 = 2.5e-9`. IEEE-754 `float64` rounding error stays below `2.3e-12`, so slope comparisons are exact.
12. Using `xStart[hi]` excludes weeds with `x[w] == x[hi]` and `y[w] < y[hi]`, which have smaller sorted index than `hi`.
13. Equal-slope weeds with `x[w] > x[lo]` have distinct `x[w]`. A stable merge sort orders each collinear group by increasing `x`, giving `onEdgeCount = pos - groupStart`.

This table lists the main arrays and their roles.

| Symbol | Role |
| --- | --- |
| `sortedX`, `sortedY` | Weed coordinates sorted by `(x, y)` |
| `origToSorted` | Maps 1-based input vertex index to sorted index |
| `sameXBelow` | Count of weeds with equal `x` and smaller `y` |
| `xStart` | First sorted index sharing the same `x` coordinate |
| `belowCount` | Weeds strictly below segment `(lo, hi)` with `x[lo] < x < x[hi]` |
| `onEdgeCount` | Weeds strictly on segment `(lo, hi)` excluding endpoints |
| `rowStamp` | Generation stamp enabling lazy per-row computation |

All arrays are statically sized for `N <= 1000` with zero per-case heap clearing.

### Worked Example

On the sample input, the 6 weeds sorted by `(x, y)` are:

| Sorted index | Orig index | `(x, y)` | `sameXBelow` | `xStart` |
| --- | --- | --- | --- | --- |
| `0` | `5` | `(-1, -2)` | `0` | `0` |
| `1` | `6` | `(-1, 1)` | `1` | `0` |
| `2` | `4` | `(1, -1)` | `0` | `2` |
| `3` | `1` | `(1, 1)` | `1` | `2` |
| `4` | `3` | `(2, 3)` | `0` | `4` |
| `5` | `2` | `(3, 2)` | `0` | `5` |

Consider the first polygon with original vertices `5, 4, 3`, mapped to sorted indices `0, 2, 4`. Its signed double area is positive, so traversal stays `0 -> 2 -> 4 -> 0`.

This table traces the three directed edges.

| Edge | Direction | `sameXBelow` | `belowCount` | `onEdgeCount` | `y` slope term | Delta |
| --- | --- | --- | --- | --- | --- | --- |
| `0 -> 2` | left to right | `0` | `0` | `0` | `-1` (`y: -2 -> -1`) | `-1` |
| `2 -> 4` | left to right | `0` | `0` | `0` | `-1` (`y: -1 -> 3`) | `-1` |
| `4 -> 0` | right to left | `0` | `2` | `0` | `+1` (`y: 3 -> -2`) | `+3` |

The edge sum is `-1 - 1 + 3 = 1`. Vertex `3` `(1, 1)` sits inside and was counted in `belowCount[0][4]`.

Next, test whether `d = (1, eps)` lies inside each vertex wedge. It does when `halfB == 1` and `halfA == 0`, or when both match and `cross(fwd - mid, back - mid) < 0`.

| Vertex | `back - mid` | `fwd - mid` | `halfA`, `halfB` | `dInside` | Added |
| --- | --- | --- | --- | --- | --- |
| `0` | `(3, 5)` | `(2, 1)` | `0`, `0` (`cross = +7`) | `false` | `+1` |
| `2` | `(-2, -1)` | `(1, 4)` | `1`, `0` | `false` | `+1` |
| `4` | `(-1, -4)` | `(-3, -5)` | `1`, `1` (`cross = +7`) | `false` | `+1` |

The three vertex adjustments add `+3`. Combining edge sum `1` with vertex sum `3` yields `4`, matching the sample output.

## Code

Source file: [solution.nim](solution.nim) (`11920` bytes, `378` lines, `12298` CRLF-safe bytes, zero comments).

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxWeeds = 1005
  bitWords = 16
  firstDigitCode = 48
  lastDigitCode = 57
  minusCode = 45
  plusCode = 43

type
  PointRec = object
    coordX: int32
    coordY: int32
    origIdx: int32

  SlopeRec = object
    slope: float64
    idx: int32

proc popcount64(value: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  inputBuf = newString(readChunkBytes)
  inputPos = 0
  inputLen = 0
  outputBuf = newString(flushBlockBytes)
  outputPos = 0
  numBuf: array[32, char]

  rawPoints: array[maxWeeds, PointRec]
  pointScratch: array[maxWeeds, PointRec]
  sortedX: array[maxWeeds, int32]
  sortedY: array[maxWeeds, int32]
  origToSorted: array[maxWeeds, int32]
  sameXBelow: array[maxWeeds, int32]
  xStart: array[maxWeeds, int32]
  rowStamp: array[maxWeeds, int32]
  currentStamp: int32 = 0

  belowCount: array[maxWeeds * maxWeeds, uint16]
  onEdgeCount: array[maxWeeds * maxWeeds, uint16]
  polyVerts: array[maxWeeds, int32]
  slopeItems: array[maxWeeds, SlopeRec]
  slopeScratch: array[maxWeeds, SlopeRec]

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc ensureOutputSpace(needed: int) =
  if outputPos + needed > flushBlockBytes:
    flushOutput()

proc writeCaseHeader(caseIdx: int) =
  ensureOutputSpace(32)
  outputBuf[outputPos] = 'C'
  outputBuf[outputPos + 1] = 'a'
  outputBuf[outputPos + 2] = 's'
  outputBuf[outputPos + 3] = 'e'
  outputBuf[outputPos + 4] = ' '
  outputBuf[outputPos + 5] = '#'
  outputPos += 6
  var value = caseIdx
  var len = 0
  while value > 0:
    numBuf[len] = chr(firstDigitCode + (value - (value div 10) * 10))
    value = value div 10
    inc len
  for i in countdown(len - 1, 0):
    outputBuf[outputPos] = numBuf[i]
    inc outputPos
  outputBuf[outputPos] = ':'
  outputBuf[outputPos + 1] = '\n'
  outputPos += 2

proc writeIntLine(value: int) =
  ensureOutputSpace(24)
  var cur = value
  if cur == 0:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  if cur < 0:
    outputBuf[outputPos] = '-'
    inc outputPos
    cur = -cur
  var len = 0
  while cur > 0:
    let nextVal = cur div 10
    numBuf[len] = chr(firstDigitCode + (cur - nextVal * 10))
    cur = nextVal
    inc len
  for i in countdown(len - 1, 0):
    outputBuf[outputPos] = numBuf[i]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc nextByte(): int =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], readChunkBytes)
    inputPos = 0
    if inputLen <= 0:
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc nextInt(outVal: var int): bool =
  var ch = nextByte()
  while ch >= 0 and ch != minusCode and ch != plusCode and (ch < firstDigitCode or ch > lastDigitCode):
    ch = nextByte()
  if ch < 0:
    return false
  var negative = false
  if ch == minusCode:
    negative = true
    ch = nextByte()
  elif ch == plusCode:
    ch = nextByte()
  var value = 0
  while ch >= firstDigitCode and ch <= lastDigitCode:
    value = value * 10 + (ch - firstDigitCode)
    ch = nextByte()
  if negative:
    value = -value
  outVal = value
  result = true

proc sortPoints(pointCount: int) =
  var width = 1
  while width < pointCount:
    var leftBegin = 0
    while leftBegin < pointCount:
      let midIndex = if leftBegin + width < pointCount: leftBegin + width else: pointCount
      let rightEnd = if leftBegin + width * 2 < pointCount: leftBegin + width * 2 else: pointCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        let leftPt = rawPoints[leftPos]
        let rightPt = rawPoints[rightPos]
        if leftPt.coordX < rightPt.coordX or
           (leftPt.coordX == rightPt.coordX and leftPt.coordY <= rightPt.coordY):
          pointScratch[writePos] = leftPt
          inc leftPos
        else:
          pointScratch[writePos] = rightPt
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        pointScratch[writePos] = rawPoints[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        pointScratch[writePos] = rawPoints[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< pointCount:
      rawPoints[idx] = pointScratch[idx]
    width = width shl 1

proc sortSlopeItems(itemCount: int): bool =
  var width = 1
  var inMain = true
  while width < itemCount:
    var leftBegin = 0
    if inMain:
      while leftBegin < itemCount:
        let midIndex = if leftBegin + width < itemCount: leftBegin + width else: itemCount
        let rightEnd = if leftBegin + width * 2 < itemCount: leftBegin + width * 2 else: itemCount
        var leftPos = leftBegin
        var rightPos = midIndex
        var writePos = leftBegin
        while leftPos < midIndex and rightPos < rightEnd:
          if slopeItems[leftPos].slope <= slopeItems[rightPos].slope:
            slopeScratch[writePos] = slopeItems[leftPos]
            inc leftPos
          else:
            slopeScratch[writePos] = slopeItems[rightPos]
            inc rightPos
          inc writePos
        while leftPos < midIndex:
          slopeScratch[writePos] = slopeItems[leftPos]
          inc leftPos
          inc writePos
        while rightPos < rightEnd:
          slopeScratch[writePos] = slopeItems[rightPos]
          inc rightPos
          inc writePos
        leftBegin = rightEnd
    else:
      while leftBegin < itemCount:
        let midIndex = if leftBegin + width < itemCount: leftBegin + width else: itemCount
        let rightEnd = if leftBegin + width * 2 < itemCount: leftBegin + width * 2 else: itemCount
        var leftPos = leftBegin
        var rightPos = midIndex
        var writePos = leftBegin
        while leftPos < midIndex and rightPos < rightEnd:
          if slopeScratch[leftPos].slope <= slopeScratch[rightPos].slope:
            slopeItems[writePos] = slopeScratch[leftPos]
            inc leftPos
          else:
            slopeItems[writePos] = slopeScratch[rightPos]
            inc rightPos
          inc writePos
        while leftPos < midIndex:
          slopeItems[writePos] = slopeScratch[leftPos]
          inc leftPos
          inc writePos
        while rightPos < rightEnd:
          slopeItems[writePos] = slopeScratch[rightPos]
          inc rightPos
          inc writePos
        leftBegin = rightEnd
    inMain = not inMain
    width = width shl 1
  result = inMain

proc ensureRow(leftIdx, weedCount: int) =
  if rowStamp[leftIdx] == currentStamp:
    return
  rowStamp[leftIdx] = currentStamp
  let originX = sortedX[leftIdx]
  let originY = sortedY[leftIdx]
  var itemCount = 0
  for rightIdx in leftIdx + 1 ..< weedCount:
    let dx = sortedX[rightIdx] - originX
    if dx > 0:
      let dy = sortedY[rightIdx] - originY
      slopeItems[itemCount] = SlopeRec(slope: float64(dy) / float64(dx), idx: int32(rightIdx))
      inc itemCount
  if itemCount == 0:
    return
  let inMain = sortSlopeItems(itemCount)
  if not inMain:
    for idx in 0 ..< itemCount:
      slopeItems[idx] = slopeScratch[idx]
  var seenBits: array[bitWords, uint64]
  let rowBase = leftIdx * weedCount
  var groupStart = 0
  while groupStart < itemCount:
    let groupSlope = slopeItems[groupStart].slope
    var groupEnd = groupStart + 1
    while groupEnd < itemCount and slopeItems[groupEnd].slope == groupSlope:
      inc groupEnd
    for pos in groupStart ..< groupEnd:
      let targetIdx = int(slopeItems[pos].idx)
      let limitIdx = int(xStart[targetIdx])
      let fullWords = limitIdx shr 6
      let tailBits = limitIdx and 63
      var strictCnt = 0
      for wordIdx in 0 ..< fullWords:
        strictCnt += int(popcount64(seenBits[wordIdx]))
      if tailBits > 0:
        let tailMask = (1'u64 shl tailBits) - 1'u64
        strictCnt += int(popcount64(seenBits[fullWords] and tailMask))
      belowCount[rowBase + targetIdx] = uint16(strictCnt)
      onEdgeCount[rowBase + targetIdx] = uint16(pos - groupStart)
    for pos in groupStart ..< groupEnd:
      let targetIdx = int(slopeItems[pos].idx)
      let wordIdx = targetIdx shr 6
      seenBits[wordIdx] = seenBits[wordIdx] or (1'u64 shl (targetIdx and 63))
    groupStart = groupEnd

proc halfPlane(dx, dy: int64): int =
  if dy < 0 or (dy == 0 and dx > 0): 1 else: 0

proc countCoveredWeeds(polyLen, weedCount: int): int =
  var signedArea2: int64 = 0
  var prevVert = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let currVert = int(polyVerts[i])
    signedArea2 += int64(sortedX[prevVert]) * int64(sortedY[currVert]) -
                   int64(sortedY[prevVert]) * int64(sortedX[currVert])
    prevVert = currVert
  if signedArea2 < 0:
    var leftPos = 0
    var rightPos = polyLen - 1
    while leftPos < rightPos:
      let tempVert = polyVerts[leftPos]
      polyVerts[leftPos] = polyVerts[rightPos]
      polyVerts[rightPos] = tempVert
      inc leftPos
      dec rightPos

  var totalCovered = 0
  var edgeStart = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let edgeEnd = int(polyVerts[i])
    let startX = sortedX[edgeStart]
    let startY = sortedY[edgeStart]
    let endX = sortedX[edgeEnd]
    let endY = sortedY[edgeEnd]
    if startX < endX:
      ensureRow(edgeStart, weedCount)
      let flatIdx = edgeStart * weedCount + edgeEnd
      totalCovered -= int(sameXBelow[edgeStart]) + int(belowCount[flatIdx])
      if endY > startY:
        dec totalCovered
    elif startX > endX:
      ensureRow(edgeEnd, weedCount)
      let flatIdx = edgeEnd * weedCount + edgeStart
      totalCovered += int(sameXBelow[edgeEnd]) + int(belowCount[flatIdx]) + int(onEdgeCount[flatIdx])
      if startY > endY:
        inc totalCovered
    else:
      if endY > startY:
        totalCovered += edgeEnd - edgeStart - 1
    edgeStart = edgeEnd

  var backVert = int(polyVerts[polyLen - 2])
  var midVert = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let fwdVert = int(polyVerts[i])
    let ax = int64(sortedX[backVert] - sortedX[midVert])
    let ay = int64(sortedY[backVert] - sortedY[midVert])
    let bx = int64(sortedX[fwdVert] - sortedX[midVert])
    let by = int64(sortedY[fwdVert] - sortedY[midVert])
    let halfA = halfPlane(ax, ay)
    let halfB = halfPlane(bx, by)
    let dInside = (halfB == 1 and halfA == 0) or
                  (halfB == halfA and (bx * ay - by * ax) < 0)
    if not dInside:
      inc totalCovered
    backVert = midVert
    midVert = fwdVert

  result = totalCovered

proc solve() =
  var testCount = 0
  if not nextInt(testCount):
    return
  for caseIdx in 1 .. testCount:
    var weedCount = 0
    if not nextInt(weedCount):
      break
    for idx in 0 ..< weedCount:
      var wx = 0
      var wy = 0
      discard nextInt(wx)
      discard nextInt(wy)
      rawPoints[idx] = PointRec(coordX: int32(wx), coordY: int32(wy), origIdx: int32(idx))
    sortPoints(weedCount)
    var runStart = 0
    for idx in 0 ..< weedCount:
      sortedX[idx] = rawPoints[idx].coordX
      sortedY[idx] = rawPoints[idx].coordY
      origToSorted[int(rawPoints[idx].origIdx)] = int32(idx)
      if idx > 0 and sortedX[idx] == sortedX[idx - 1]:
        sameXBelow[idx] = int32(idx - runStart)
        xStart[idx] = int32(runStart)
      else:
        runStart = idx
        sameXBelow[idx] = 0
        xStart[idx] = int32(idx)
    inc currentStamp
    var polyCount = 0
    discard nextInt(polyCount)
    writeCaseHeader(caseIdx)
    for polyIdx in 0 ..< polyCount:
      var polyLen = 0
      discard nextInt(polyLen)
      for vertPos in 0 ..< polyLen:
        var origVert = 0
        discard nextInt(origVert)
        polyVerts[vertPos] = origToSorted[origVert - 1]
      writeIntLine(countCoveredWeeds(polyLen, weedCount))
  flushOutput()

solve()
```

## Complexity

- Sorting the weeds takes `O(N log N)` time per test case.
- Building one lazy row takes `O(N log N + N * (N / 64))` time.
- Worst-case preprocessing across all rows takes `O(N^2 log N + N^3 / 64)` time per case.
- Answering all polygons takes `O(sum Si)` time after their endpoint rows are built.
- Static memory is about `4 MB` for `belowCount` and `onEdgeCount`, plus `O(N)` scratch arrays and `512 KB` of I/O buffers.

This table reports the measured results from the level-2 suite (`65` unique cases, `32` random seeds, `18` populated classes plus `2` documented skips).

| Compiler | Slowest case (`13_long_run`) | Output gate (`09_max_output`) | Input stress (`08_max_input`) | Time limit |
| --- | --- | --- | --- | --- |
| Nim 0.19.4 | `1157 ms` | `22 ms` (`500992 B`) | `58 ms` (`7816730 B`) | `7000 ms` |
| Nim 2.4.2 | `1033 ms` | `22 ms` (`500992 B`) | `58 ms` (`7816730 B`) | `7000 ms` |
