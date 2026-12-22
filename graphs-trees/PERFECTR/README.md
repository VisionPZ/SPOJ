# PERFECTR — Perfect Road (SPOJ)

Problem URL: https://www.spoj.com/problems/PERFECTR/

## Problem

You receive integer `(x, y)` coordinates for `N` houses connected perpendicularly to one horizontal main road. Pick an integer height `Y` for the main road that minimizes the largest distance between any two houses, and print that distance.

Two houses with the same `x` coordinate share one street, so their distance is `|y1 - y2|`. Two houses with different `x` coordinates travel through the road, so their distance is `|x1 - x2| + |y1 - Y| + |y2 - Y|`.

### Input

- Line 1 holds `T`, the number of test cases.
- Each test case starts with `N`, the number of houses.
- The next `N` lines each hold two integers `x` and `y`.

### Output

Print the minimum possible maximum pairwise distance for each test case on its own line.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `3 <= T <= 1000` |
| Houses per case `N` | `2 <= N <= 50` |
| Coordinates `x`, `y` | `-10^9 <= x, y <= 10^9` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All coordinates are integers, and pairwise distances can reach `4 * 10^9`, requiring 64-bit integers.

### Sample

Input:

```text
3
3
1 4
4 1
1 1
5
-1 -1
-2 3
-1 -3
0 0
2 3
4
1 1
1 10
1 100
1 1000
```

Output:

```text
6
9
999
```

## Idea

Picture sliding a horizontal ruler up and down behind a row of pins hanging on vertical wires. Moving the ruler changes distances only between pins on different wires, never between pins on the same wire.

The program splits distances into two parts: shared vertical streets, and distinct `x` coordinates. Distinct `x` pairs form a convex curve in `Y` (one bottom valley). It captures that curve with `boundA`, `boundB`, and `boundC` in one pass.

Then the program finds the valley floor at `(boundA - boundB) div 4` and checks the three neighboring integer road heights. A naive search tries every integer `Y` across a range of `2 * 10^9` and loops over all pairs for each height.

Tracking four top-two values, sorting by `x` once, and checking three heights solves each case in near-linear time.

## Why It Works

1. Any pair with `x1 == x2` has distance `|y1 - y2|`, independent of `Y`.
2. Any pair with `x1 != x2` has distance `|x1 - x2| + |y1 - Y| + |y2 - Y|`.
3. For any two numbers, `|y1 - Y| + |y2 - Y|` equals `max(y1 + y2 - 2Y, -y1 - y2 + 2Y, |y1 - y2|)`.
4. Taking the maximum over all different-`x` pairs yields `max(boundA - 2Y, boundB + 2Y, boundC)`.
5. Writing `|x1 - x2|` as `max((x1 - x2), (x2 - x1))` factors each constant into a sum of two single-point values.
6. Maximizing `p1 + q2` across distinct `x` coordinates needs only the largest value and the largest value at a second `x` coordinate.
7. The lines `boundA - 2Y` and `boundB + 2Y` cross at `(boundA - boundB) / 4`.
8. Checking `baseRoadY - 1`, `baseRoadY`, and `baseRoadY + 1` covers both floor and ceiling even when truncation moves negative quotients toward zero.
9. When `(boundA - boundB) mod 4 == 2`, the midpoint sits at a half-integer, so adjacent integers give a strictly higher value than the fractional crossing.
10. If all houses share one `x` coordinate, `topPlusPlus.hasSecond` stays `false`, and the answer is `sameMax`.

This table defines the key constants and state used by the program.

| Term | Meaning |
| --- | --- |
| `sameMax` | Largest `|y1 - y2|` among houses sharing one `x` |
| `boundA` | Max `|x1 - x2| + y1 + y2` across distinct `x` |
| `boundB` | Max `|x1 - x2| - y1 - y2` across distinct `x` |
| `boundC` | Max `|x1 - x2| + |y1 - y2|` across distinct `x` |
| `baseRoadY` | Truncated integer quotient `(boundA - boundB) div 4` |

Every term fits in a signed 64-bit integer with wide headroom above `4 * 10^9`.

### Worked Example

Consider the second sample case with `N = 5` houses.

This table lists each house and its four signed values tracked by `updateTopTwo`.

| House | `x` | `y` | `x + y` | `-x + y` | `x - y` | `-x - y` |
| --- | --- | --- | --- | --- | --- | --- |
| `0` | `-1` | `-1` | `-2` | `0` | `0` | `2` |
| `1` | `-2` | `3` | `1` | `5` | `-5` | `-1` |
| `2` | `-1` | `-3` | `-4` | `-2` | `2` | `4` |
| `3` | `0` | `0` | `0` | `0` | `0` | `0` |
| `4` | `2` | `3` | `5` | `1` | `-1` | `-5` |

Sorting by `x` groups `(-1, -1)` and `(-1, -3)` together, giving `sameMax = 2`.

This table shows the top two distinct-`x` entries collected for each tracker.

| Tracker | Best `(value, x)` | Second distinct-`x` value |
| --- | --- | --- |
| `topPlusPlus` (`x + y`) | `(5, 2)` | `1` |
| `topMinusPlus` (`-x + y`) | `(5, -2)` | `1` |
| `topPlusMinus` (`x - y`) | `(2, -1)` | `0` |
| `topMinusMinus` (`-x - y`) | `(4, -1)` | `0` |

Because `topPlusMinus` and `topMinusMinus` share `firstX = -1`, `bestCross` pairs each top value with the rival second value. That gives `max(2 + 0, 0 + 4) = 4`.

So `boundA = 5 + 5 = 10`, `boundB = 4`, and `boundC = max(5 + 4, 2 + 5) = 9`.

With `baseRoadY = (10 - 4) div 4 = 1`, the program checks `Y` in `{0, 1, 2}`:

This table evaluates the objective at the three candidate heights.

| Candidate `Y` | `boundA - 2Y` | `boundB + 2Y` | `boundC` | Maximum |
| --- | --- | --- | --- | --- |
| `0` | `10` | `4` | `9` | `10` |
| `1` | `8` | `6` | `9` | `9` |
| `2` | `6` | `8` | `9` | `9` |

The minimum across distinct-`x` pairs is `9`, which beats `sameMax = 2`, so the program prints `9`.

## Code

Bulk input and signed 64-bit parsing read the full input once and handle optional signs and whitespace.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= firstDigitCode and code <= lastDigitCode) or code == minusCode or code == plusCode:
      break
    inc scanPos
  var sign: int64 = 1
  if scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code == minusCode:
      sign = -1
      inc scanPos
    elif code == plusCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  result = value * sign
```

The loop runs over all `inputData.len` bytes once. Using `int64` avoids 32-bit overflow on extreme coordinates. Cost is `O(input bytes)`.

Buffered output formats each answer into a stack array and flushes in `256 KiB` chunks.

```nim
proc appendInt64Line(buffer: var string, value: int64) =
  var digits: array[24, char]
  var count = 0
  var current = value
  if current == 0:
    digits[0] = '0'
    count = 1
  else:
    if current < 0:
      buffer.add '-'
      current = -current
    while current > 0:
      let nextVal = current div 10
      digits[count] = chr(firstDigitCode + int(current - nextVal * 10))
      current = nextVal
      inc count
  while count > 0:
    dec count
    buffer.add digits[count]
  buffer.add '\n'
  if buffer.len >= flushBlockBytes:
    stdout.write buffer
    buffer.setLen 0
```

A 24-character array holds any signed 64-bit integer without heap allocation. The chunk check prevents per-line write overhead. Cost is `O(digits)` per test case.

The `TopTwo` helpers keep the best two values from distinct `x` coordinates and combine any pair of trackers.

```nim
proc updateTopTwo(tracker: var TopTwo, value, coordX: int64) =
  if not tracker.hasFirst or value > tracker.firstVal:
    if tracker.hasFirst and coordX != tracker.firstX:
      tracker.secondVal = tracker.firstVal
      tracker.hasSecond = true
    tracker.firstVal = value
    tracker.firstX = coordX
    tracker.hasFirst = true
  elif coordX != tracker.firstX and (not tracker.hasSecond or value > tracker.secondVal):
    tracker.secondVal = value
    tracker.hasSecond = true

proc bestCross(firstTop, secondTop: TopTwo): int64 =
  if firstTop.firstX != secondTop.firstX:
    return firstTop.firstVal + secondTop.firstVal
  let firstChoice = firstTop.firstVal + secondTop.secondVal
  let secondChoice = firstTop.secondVal + secondTop.firstVal
  result = if firstChoice > secondChoice: firstChoice else: secondChoice
```

Updating preserves the old second best when a new maximum shares `firstX`. Checking `firstX != secondTop.firstX` forbids pairing two houses on one street. Cost is `O(1)` per house.

Iterative bottom-up merge sort orders points by `x` so `sameStreetMax` measures each vertical street in one sweep.

```nim
proc sortByX(coordXs, coordYs, scratchXs, scratchYs: var seq[int64], houseCount: int) =
  var width = 1
  while width < houseCount:
    var leftBegin = 0
    while leftBegin < houseCount:
      let midIndex = if leftBegin + width < houseCount: leftBegin + width else: houseCount
      let rightEnd = if leftBegin + width * 2 < houseCount: leftBegin + width * 2 else: houseCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if coordXs[leftPos] <= coordXs[rightPos]:
          scratchXs[writePos] = coordXs[leftPos]
          scratchYs[writePos] = coordYs[leftPos]
          inc leftPos
        else:
          scratchXs[writePos] = coordXs[rightPos]
          scratchYs[writePos] = coordYs[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratchXs[writePos] = coordXs[leftPos]
        scratchYs[writePos] = coordYs[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratchXs[writePos] = coordXs[rightPos]
        scratchYs[writePos] = coordYs[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< houseCount:
      coordXs[idx] = scratchXs[idx]
      coordYs[idx] = scratchYs[idx]
    width = width * 2

proc sameStreetMax(coordXs, coordYs, scratchXs, scratchYs: var seq[int64], houseCount: int): int64 =
  var isSorted = true
  for idx in 1 ..< houseCount:
    if coordXs[idx] < coordXs[idx - 1]:
      isSorted = false
      break
  if not isSorted:
    sortByX(coordXs, coordYs, scratchXs, scratchYs, houseCount)
  var maxSpan: int64 = 0
  var idx = 0
  while idx < houseCount:
    let streetX = coordXs[idx]
    var minY = coordYs[idx]
    var maxY = coordYs[idx]
    inc idx
    while idx < houseCount and coordXs[idx] == streetX:
      let currentY = coordYs[idx]
      if currentY < minY:
        minY = currentY
      if currentY > maxY:
        maxY = currentY
      inc idx
    let span = maxY - minY
    if span > maxSpan:
      maxSpan = span
  result = maxSpan
```

The sorted guard skips merging when coordinates already arrive in order. Iterative merging avoids recursion overhead and guarantees worst-case balance. Cost is `O(N log N)` per test case.

The main loop computes `boundA`, `boundB`, and `boundC`, then tests the three integer road heights around the crossing point.

```nim
    let sameMax = sameStreetMax(coordXs, coordYs, scratchXs, scratchYs, houseCount)
    var answer = sameMax
    if topPlusPlus.hasSecond:
      let boundA = bestCross(topPlusPlus, topMinusPlus)
      let boundB = bestCross(topPlusMinus, topMinusMinus)
      let crossOne = bestCross(topPlusPlus, topMinusMinus)
      let crossTwo = bestCross(topPlusMinus, topMinusPlus)
      let boundC = if crossOne > crossTwo: crossOne else: crossTwo
      let baseRoadY = (boundA - boundB) div 4
      var bestDiff = maxOfThree(boundA - 2 * baseRoadY, boundB + 2 * baseRoadY, boundC)
      for offset in -1 .. 1:
        if offset != 0:
          let roadY = baseRoadY + int64(offset)
          let candidate = maxOfThree(boundA - 2 * roadY, boundB + 2 * roadY, boundC)
          if candidate < bestDiff:
            bestDiff = candidate
      if bestDiff > answer:
        answer = bestDiff
    appendInt64Line(outputBuffer, answer)
```

Checking `topPlusPlus.hasSecond` avoids reading an unset second-best when all houses share one `x`. Checking `offset` values `-1` and `1` catches rounding gaps from truncation and `mod 4 == 2`. Cost is `O(1)` after sorting and scanning.

## Complexity

Total time is `O(sum(N log N))`, and working space is `O(max(N) + input size)`.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Update four `TopTwo` trackers | `O(N)` per case | `O(1)` |
| Sort by `x` and sweep streets | `O(N log N)` per case | `O(N)` reused |
| Evaluate three road heights | `O(1)` per case | `O(1)` |
| Buffer and flush output | `O(T)` | `O(256 KiB)` |

A brute-force scan checks `O(range(y))` integer heights across `O(N^2)` pairs per height, taking trillions of steps at `10^9` coordinates. This program solves every case directly from four signed trackers, one sort, and three integer checks.
