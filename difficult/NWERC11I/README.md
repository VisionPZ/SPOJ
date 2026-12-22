# NWERC11I — Tracking RFIDs (SPOJ)

https://www.spoj.com/problems/NWERC11I/

## Problem

A warehouse holds sensors, straight wall segments, and products on a 2D integer grid.
Each sensor reads any product within distance `r`, minus 1 unit for every wall the connecting segment intersects or touches.
For each product, output the count and sorted coordinates of all sensors that can read it.

Input starts with `T`, the number of test cases (`T <= 100`).
Each case starts with four integers `s`, `r`, `w`, and `p` for sensors, range, walls, and products.
Next come `s` sensor pairs `(xi, yi)`, `w` wall segments `(bxi, byi, exi, eyi)`, and `p` product pairs `(pxi, pyi)`.

Every pair of sensors sits at distance at least `r`.
Every wall has positive length, and no sensor or product lies on a wall.

Output `p` lines per case in input order.
Each line prints `t`, the number of matching sensors, followed by each pair as `(x, y)`.
Sort pairs by increasing `x`, breaking ties by increasing `y`.

The table below lists the constraints and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| Sensors `s` | `1 <= s <= 250000` |
| Range `r` | `1 <= r <= 25` |
| Walls `w` | `0 <= w <= 10` |
| Products `p` | `1 <= p <= 10000` |
| Coordinates | `-10000 <= x, y <= 10000` |
| Time limit | `3.468 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output follow verbatim.

```text
1
4 3 4 7
0 0
-1 3
2 3
11 5
-4 -1 5 -1
3 5 6 1
11 4 11 3
12 5 12 8
1 1
0 -2
4 4
11 2
13 5
13 7
14 5
```

```text
3 (-1, 3) (0, 0) (2, 3)
1 (0, 0)
0
0
1 (11, 5)
0
0
```

## Idea

Sort sensors into square floor tiles of side `r`, like filing books by shelf and bay.
Each product checks only its own tile and the eight neighbors, using exact integer wall checks.
A full scan takes `O(s * p)` time, while this hash grid checks at most 36 candidates in `O(1)` expected time.

## Why It Works

1. Any sensor within distance `r` of a product lies at most one tile away in both `x` and `y`.
   Using `floorDiv` maps both positive and negative coordinates to exact floor tiles without a fixed offset.
2. Splitting a side-`r` square into four sub-squares of side `r/2` gives each sub-square a diagonal below `r`.
   So each tile holds at most 4 sensors, and a 3x3 tile neighborhood holds at most 36 sensors.
3. A radius-`r` disk holds at most 7 points at pairwise distance `r` (6 on the rim, 1 at the center).
   That keeps wall checks and insertion sorting per product tiny.
4. Comparing squared distance `dx^2 + dy^2 <= (r - wallHits)^2` avoids floating-point square roots and rounding drift.
   If `r - wallHits` drops below 0, the sensor is rejected immediately instead of squaring a negative range.
5. Storing `sensorCell` rejects hash-slot collisions from other tiles so no sensor is counted twice.
6. Incrementing `currentStamp` clears the hash table between test cases in `O(1)` time without zeroing memory.

The table below defines each formula used in the program.

| Term | Formula | Meaning |
| --- | --- | --- |
| `cellX`, `cellY` | `floorDiv(x, r)`, `floorDiv(y, r)` | Exact floor tile coordinates of side `r` |
| `cellKey` | `packCell(cellX, cellY)` | Lossless 64-bit key for any 32-bit tile pair |
| `distSq` | `(sX - pX)^2 + (sY - pY)^2` | Exact squared Euclidean distance |
| `crossProduct` | `(bX - aX)(cY - aY) - (bY - aY)(cX - aX)` | Signed orientation test without floats |
| `remainingRange` | `r - wallHits` | Effective sensor range after walls hit |

Each formula uses exact integers within 64-bit bounds, so no rounding error enters the answer.

The script-generated trace below walks through the sample (`r = 3`, four walls).

| Product | Tile | Candidate sensor | `distSq` | `wallHits` | `remainingRange` | Accepted |
| --- | --- | --- | --- | --- | --- | --- |
| `(1, 1)` | `(0, 0)` | `(0, 0)` | `2` | `0` | `3` | `True` |
| `(1, 1)` | `(0, 0)` | `(-1, 3)` | `8` | `0` | `3` | `True` |
| `(1, 1)` | `(0, 0)` | `(2, 3)` | `5` | `0` | `3` | `True` |
| `(0, -2)` | `(0, -1)` | `(0, 0)` | `4` | `1` | `2` | `True` |
| `(4, 4)` | `(1, 1)` | `(2, 3)` | `5` | `1` | `2` | `False` |
| `(11, 2)` | `(3, 0)` | `(11, 5)` | `9` | `1` | `2` | `False` |
| `(13, 5)` | `(4, 1)` | `(11, 5)` | `4` | `1` | `2` | `True` |
| `(13, 7)` | `(4, 2)` | `(11, 5)` | `8` | `1` | `2` | `False` |
| `(14, 5)` | `(4, 1)` | `(11, 5)` | `9` | `1` | `2` | `False` |

Every boundary hit (`distSq == 4` with `remainingRange == 2`) passes, and every miss (`5`, `8`, `9`) fails.

## Code

Bulk input reads stdin once into a single growable buffer (`readChunkBytes = 1048576`).

```nim
proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer
```

Each read appends bytes in `1 MiB` blocks, stopping at EOF.
Total cost is `O(input bytes)`.

The hand scanner parses signed integers without allocating token strings.

```nim
proc readNextInt(inputData: string, scanPos: var int, inputLen: int,
                 parsedValue: var int64): bool =
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      break
    if (ch == '-' or ch == '+') and scanPos + 1 < inputLen and
       inputData[scanPos + 1] >= '0' and inputData[scanPos + 1] <= '9':
      break
    inc scanPos
  if scanPos >= inputLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var currentValue = 0'i64
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    currentValue = currentValue * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  if isNegative:
    currentValue = -currentValue
  parsedValue = currentValue
  result = true
```

It handles negative values, leading zeros, tabs, blank lines, byte-order marks, and EOF without a newline.
Total cost is `O(input bytes)`.

The tile helpers compute true floor division, pack both coordinates into one 64-bit key, and hash into `tableSize` (`1048576`) slots.

```nim
proc floorDiv(value, divisor: int64): int64 {.inline.} =
  let quotient = value div divisor
  if value < 0'i64 and (value mod divisor) != 0'i64:
    result = quotient - 1'i64
  else:
    result = quotient

proc packCell(cellX, cellY: int64): int64 {.inline.} =
  cast[int64]((cast[uint64](cellX) shl 32) or (cast[uint64](cellY) and 0xffffffff'u64))

proc hashCell(cellKey: int64, mixSeed: uint32): int {.inline.} =
  let rawKey = cast[uint64](cellKey)
  let lowPart = uint32(rawKey and 0xffffffff'u64)
  let highPart = uint32((rawKey shr 32) and 0xffffffff'u64)
  var hashValue = (lowPart * 0x9e3779b1'u32) xor (highPart * 0x85ebca6b'u32) xor mixSeed
  hashValue = hashValue xor (hashValue shr 16)
  hashValue = hashValue * 0x85ebca6b'u32
  hashValue = hashValue xor (hashValue shr 13)
  hashValue = hashValue * 0xc2b2ae35'u32
  hashValue = hashValue xor (hashValue shr 16)
  result = int(hashValue and uint32(tableMask))
```

Packing both 32-bit halves handles negative coordinates without fixed offsets or bounds drops.
Each call runs in `O(1)` time.

Exact 64-bit orientation checks decide whether two bounding-box-overlapping segments intersect or touch.

```nim
proc crossProduct(originX, originY, firstX, firstY,
                  secondX, secondY: int64): int64 {.inline.} =
  (firstX - originX) * (secondY - originY) - (firstY - originY) * (secondX - originX)

proc segmentsIntersect(segStartX, segStartY, segEndX, segEndY,
                       wallStartX, wallStartY, wallEndX, wallEndY: int64): bool {.inline.} =
  let firstOrient = crossProduct(segStartX, segStartY, segEndX, segEndY, wallStartX, wallStartY)
  let secondOrient = crossProduct(segStartX, segStartY, segEndX, segEndY, wallEndX, wallEndY)
  if (firstOrient > 0'i64 and secondOrient > 0'i64) or
     (firstOrient < 0'i64 and secondOrient < 0'i64):
    return false
  let thirdOrient = crossProduct(wallStartX, wallStartY, wallEndX, wallEndY, segStartX, segStartY)
  let fourthOrient = crossProduct(wallStartX, wallStartY, wallEndX, wallEndY, segEndX, segEndY)
  if (thirdOrient > 0'i64 and fourthOrient > 0'i64) or
     (thirdOrient < 0'i64 and fourthOrient < 0'i64):
    return false
  result = true
```

Checking `> 0` and `< 0` separately treats collinear overlaps and endpoint touches as intersections.
Each call avoids division and floating point in `O(1)` time.

Each sensor is inserted into its stamped tile bucket in `O(1)` time.

```nim
    for sensorIdx in 0 ..< sensorCount:
      discard readNextInt(inputData, scanPos, inputLen, coordX)
      discard readNextInt(inputData, scanPos, inputLen, coordY)
      sensorX[sensorIdx] = coordX
      sensorY[sensorIdx] = coordY
      let cellX = floorDiv(coordX, rangeLimit)
      let cellY = floorDiv(coordY, rangeLimit)
      let cellKey = packCell(cellX, cellY)
      let slot = hashCell(cellKey, mixSeed)
      if slotStamp[slot] != currentStamp:
        slotStamp[slot] = currentStamp
        slotHead[slot] = -1'i32
      sensorCell[sensorIdx] = cellKey
      sensorNext[sensorIdx] = slotHead[slot]
      slotHead[slot] = int32(sensorIdx)
```

Checking `slotStamp[slot] != currentStamp` resets a bucket lazily on first touch per case.
Total build cost is `O(s)` per case.

Each product scans the 3x3 tile neighborhood, filters walls with early exit, and inserts matches in sorted order.

```nim
      for offsetX in -1 .. 1:
        let targetCellX = baseCellX + int64(offsetX)
        for offsetY in -1 .. 1:
          let targetCellY = baseCellY + int64(offsetY)
          let targetKey = packCell(targetCellX, targetCellY)
          let slot = hashCell(targetKey, mixSeed)
          if slotStamp[slot] != currentStamp:
            continue
          var sensorIdx = int(slotHead[slot])
          while sensorIdx >= 0:
            if sensorCell[sensorIdx] == targetKey:
              let sX = sensorX[sensorIdx]
              let sY = sensorY[sensorIdx]
              let deltaX = sX - coordX
              let deltaY = sY - coordY
              let distSq = deltaX * deltaX + deltaY * deltaY
              if distSq <= maxRangeSq:
                var blocked = false
                if wallCount > 0:
                  let segMinX = if sX < coordX: sX else: coordX
                  let segMaxX = if sX > coordX: sX else: coordX
                  let segMinY = if sY < coordY: sY else: coordY
                  let segMaxY = if sY > coordY: sY else: coordY
                  var wallHits = 0'i64
                  for wallIdx in 0 ..< wallCount:
                    if segMaxX < wallMinX[wallIdx] or segMinX > wallMaxX[wallIdx] or
                       segMaxY < wallMinY[wallIdx] or segMinY > wallMaxY[wallIdx]:
                      continue
                    if segmentsIntersect(sX, sY, coordX, coordY,
                                         wallStartX[wallIdx], wallStartY[wallIdx],
                                         wallEndX[wallIdx], wallEndY[wallIdx]):
                      inc wallHits
                      let remainingRange = rangeLimit - wallHits
                      if remainingRange < 0'i64 or distSq > remainingRange * remainingRange:
                        blocked = true
                        break
                if not blocked:
                  let insertStart = matchedSensors.len
                  matchedSensors.add(int32(sensorIdx))
                  var insertPos = insertStart
                  while insertPos > 0:
                    let prevIdx = matchedSensors[insertPos - 1]
                    let prevX = sensorX[prevIdx]
                    if prevX > sX or (prevX == sX and sensorY[prevIdx] > sY):
                      matchedSensors[insertPos] = prevIdx
                      dec insertPos
                    else:
                      break
                  matchedSensors[insertPos] = int32(sensorIdx)
            sensorIdx = int(sensorNext[sensorIdx])
```

The `sensorCell` check skips colliding tiles, and the bounding-box check skips distant walls before orientation math.
Breaking when `remainingRange < 0` prevents squaring a negative reduced range into a false hit.

Output appends into `outputBuffer` and flushes in `256 KiB` blocks (`flushBlockBytes = 1 shl 18`).

```nim
      outputBuffer.add($matchedSensors.len)
      for matchPos in 0 ..< matchedSensors.len:
        let foundIdx = int(matchedSensors[matchPos])
        outputBuffer.add(" (")
        outputBuffer.add($sensorX[foundIdx])
        outputBuffer.add(", ")
        outputBuffer.add($sensorY[foundIdx])
        outputBuffer.add(')')
      outputBuffer.add('\n')
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

One final flush writes the trailing partial block before exit.
Total cost is `O(output bytes)`.

## Complexity

The table below gives time and space per phase for one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(s + w + p)` | `O(input bytes)` |
| Build stamped hash grid | `O(s)` expected | `O(s + tableSize)` |
| Store wall bounding boxes | `O(w)` | `O(w)` |
| Query `p` products (`3x3` tiles) | `O(p * (1 + w))` expected | `O(1)` |
| Buffer and flush output | `O(p)` | `O(flushBlockBytes)` |
| Total per case | `O(s + p * w)` expected | `O(input bytes + s + tableSize)` |

Total runtime is `O(s + p * w)` expected per case, using `tableSize = 1048576` slots (~15 MB) reused across all cases.
A naive scan comparing every sensor against every product takes `O(s * p * w)` time, over 3000 times slower at maximum bounds.
Tile bucketing keeps both work and memory linear in the input size.
