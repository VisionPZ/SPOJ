# CIRCSCR — Circles On A Screen (SPOJ)

<https://www.spoj.com/problems/CIRCSCR/>

## Problem

You receive `T` test cases.
Each test case gives screen dimensions `w`, `h` (`1 <= w, h <= 20000`) and a circle count `n` (`1 <= n <= 100`).
Each circle gives center `(xi, yi)` inside the screen and integer radius `ri` (`0 <= ri <= 40000`).

A pixel `(x, y)` turns white when `(xi - x)^2 + (yi - y)^2 <= ri^2` holds for at least one circle.
Circles clip at the screen edges, and overlaps stay white.
Print the number of remaining black pixels for each test case.

## Idea

Checking all `w * h` pixels is too slow because a screen holds up to `4 * 10^8` pixels.
Instead, sweep across the shorter dimension so the outer loop runs at most `min(w, h) <= 20000` times.
If `w < h`, swap `w` with `h` and swap every circle's `xi` with `yi`.

Sort circles by descending radius and drop any circle fully contained inside an earlier circle.
For each circle, compute whether it covers the entire row width `[0, w - 1]` over a vertical range `[fs, fe]`.
Merge those full-row ranges so the sweep jumps across fully white bands in constant time.

The table below lists each stage of the sweep for one test case.

| Stage | Work done | Purpose |
| --- | --- | --- |
| Axis swap | Swap `x` and `y` when `w < h` | Cap the row count at `min(w, h)` |
| Containment pruning | Drop circle `i` inside circle `j` | Remove duplicates and redundant disks |
| Full-row intervals | Merge `[fs, fe]` bands | Skip rows covered by one circle |
| Incremental row sweep | Update `dx`, sort by left edge, merge spans | Count white pixels per row |

Every stage keeps the work small and avoids allocating a pixel grid.

## Why It Works

Circle `i` lies completely inside circle `j` whenever `rj >= ri` and `(xi - xj)^2 + (yi - yj)^2 <= (rj - ri)^2`.
By the triangle inequality, every pixel within distance `ri` of `(xi, yi)` also lies within distance `rj` of `(xj, yj)`.
Dropping circle `i` therefore leaves the white pixel set unchanged, and equal copies vanish automatically.

On row `y`, an active circle covers integer columns `[xi - dx, xi + dx]` where `dx = floor(sqrt(ri^2 - (y - yi)^2))`.
Because `ri <= 40000`, `ri^2 <= 1.6 * 10^9`, so `rem2 = ri^2 - dy^2` and `(dx + 1)^2` stay inside signed `int32`.
As `y` advances by one, `dx` only increases for `y <= yi` and only decreases for `y > yi`.

An exact binary integer square root initializes `dx` when a circle enters or after a full-row jump.
Clamping the left edge gives `l = max(0, ceil(xi - sqrt(ri^2 - (y - yi)^2)))`, which preserves order with the continuous left arc.
Two distinct circles intersect at most twice, so stable insertion sort does `O(n^2)` total swaps across all rows.

## Code

The Nim solution keeps all arrays static, reads stdin into a growing buffer, and writes output in `256 KB` chunks.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxCircles = 100
  FlushThreshold = 1 shl 18

var
  rawInput: string
  inputLen: int
  cursor: int
  outputBuffer: string
  rawX: array[MaxCircles, int32]
  rawY: array[MaxCircles, int32]
  rawR: array[MaxCircles, int32]
  circleX: array[MaxCircles, int32]
  circleY: array[MaxCircles, int32]
  circleR: array[MaxCircles, int32]
  circleR2: array[MaxCircles, int32]
  circleYStart: array[MaxCircles, int32]
  circleYEnd: array[MaxCircles, int32]
  circleDx: array[MaxCircles, int32]
  circleLeft: array[MaxCircles, int32]
  circleRight: array[MaxCircles, int32]
  byStart: array[MaxCircles, int32]
  activeOrder: array[MaxCircles, int32]
  fullStart: array[MaxCircles, int32]
  fullEnd: array[MaxCircles, int32]

proc readAllInput() =
  rawInput = newString(1 shl 16)
  inputLen = 0
  while true:
    if inputLen == rawInput.len:
      rawInput.setLen(rawInput.len * 2)
    let got = stdin.readBuffer(addr rawInput[inputLen], rawInput.len - inputLen)
    if got == 0:
      break
    inputLen += got
  cursor = 0

proc nextInt(resultVal: var int32): bool =
  while cursor < inputLen and ord(rawInput[cursor]) <= 32:
    inc(cursor)
  if cursor >= inputLen:
    return false
  var value: int32 = 0
  while cursor < inputLen and rawInput[cursor] >= '0' and rawInput[cursor] <= '9':
    value = value * 10 + int32(ord(rawInput[cursor]) - ord('0'))
    inc(cursor)
  resultVal = value
  return true

proc appendInt64(buffer: var string, value: int64) =
  if value == 0:
    buffer.add('0')
    return
  var digits: array[24, char]
  var count = 0
  var current = value
  while current > 0:
    digits[count] = chr(ord('0') + int(current mod 10))
    current = current div 10
    inc(count)
  for i in countdown(count - 1, 0):
    buffer.add(digits[i])

proc intSqrt(value: int64): int32 =
  if value <= 0:
    return 0
  var bit: int64 = 1'i64 shl 30
  while bit > value:
    bit = bit shr 2
  var rem = value
  var root: int64 = 0
  while bit != 0:
    if rem >= root + bit:
      rem -= root + bit
      root = (root shr 1) + bit
    else:
      root = root shr 1
    bit = bit shr 2
  return int32(root)

proc setCircleSpan(idx: int32, width: int32, dx: int32) =
  circleDx[idx] = dx
  var leftVal = circleX[idx] - dx
  if leftVal < 0:
    leftVal = 0
  var rightVal = circleX[idx] + dx
  if rightVal >= width:
    rightVal = width - 1
  circleLeft[idx] = leftVal
  circleRight[idx] = rightVal

proc solveCase(initialW: int32, initialH: int32, count: int32): int64 =
  var width = initialW
  var height = initialH
  let swapAxes = width < height
  if swapAxes:
    let temp = width
    width = height
    height = temp
  for i in 0..<count:
    var xi: int32
    var yi: int32
    var ri: int32
    discard nextInt(xi)
    discard nextInt(yi)
    discard nextInt(ri)
    if swapAxes:
      rawX[i] = yi
      rawY[i] = xi
    else:
      rawX[i] = xi
      rawY[i] = yi
    rawR[i] = ri
  let totalPixels = int64(width) * int64(height)
  if count <= 0:
    return totalPixels
  for i in 1..<count:
    let keyX = rawX[i]
    let keyY = rawY[i]
    let keyR = rawR[i]
    var j = i - 1
    while j >= 0 and rawR[j] < keyR:
      rawX[j + 1] = rawX[j]
      rawY[j + 1] = rawY[j]
      rawR[j + 1] = rawR[j]
      dec(j)
    rawX[j + 1] = keyX
    rawY[j + 1] = keyY
    rawR[j + 1] = keyR
  var keptCount: int32 = 0
  for i in 0..<count:
    let xi = rawX[i]
    let yi = rawY[i]
    let ri = rawR[i]
    var contained = false
    for j in 0..<keptCount:
      let dr = int64(circleR[j] - ri)
      let ddx = int64(xi - circleX[j])
      let ddy = int64(yi - circleY[j])
      if ddx * ddx + ddy * ddy <= dr * dr:
        contained = true
        break
    if not contained:
      circleX[keptCount] = xi
      circleY[keptCount] = yi
      circleR[keptCount] = ri
      inc(keptCount)
  if keptCount == 0:
    return totalPixels
  var minY = height
  var maxY: int32 = -1
  var fullCount: int32 = 0
  for i in 0..<keptCount:
    let xi = circleX[i]
    let yi = circleY[i]
    let ri = circleR[i]
    let r2 = ri * ri
    circleR2[i] = r2
    var ys = yi - ri
    if ys < 0:
      ys = 0
    var ye = yi + ri
    if ye >= height:
      ye = height - 1
    circleYStart[i] = ys
    circleYEnd[i] = ye
    byStart[i] = int32(i)
    if ys < minY:
      minY = ys
    if ye > maxY:
      maxY = ye
    let rightSide = width - 1 - xi
    let maxSide = if xi >= rightSide: xi else: rightSide
    let maxSide2 = int64(maxSide) * int64(maxSide)
    if int64(r2) >= maxSide2:
      let dyMax = intSqrt(int64(r2) - maxSide2)
      var fs = yi - dyMax
      if fs < 0:
        fs = 0
      var fe = yi + dyMax
      if fe >= height:
        fe = height - 1
      if fs == 0 and fe == height - 1:
        return 0'i64
      fullStart[fullCount] = fs
      fullEnd[fullCount] = fe
      inc(fullCount)
  var mergedFullCount: int32 = 0
  if fullCount > 0:
    for i in 1..<fullCount:
      let keyS = fullStart[i]
      let keyE = fullEnd[i]
      var j = i - 1
      while j >= 0 and fullStart[j] > keyS:
        fullStart[j + 1] = fullStart[j]
        fullEnd[j + 1] = fullEnd[j]
        dec(j)
      fullStart[j + 1] = keyS
      fullEnd[j + 1] = keyE
    mergedFullCount = 1
    for i in 1..<fullCount:
      if fullStart[i] <= fullEnd[mergedFullCount - 1] + 1:
        if fullEnd[i] > fullEnd[mergedFullCount - 1]:
          fullEnd[mergedFullCount - 1] = fullEnd[i]
      else:
        fullStart[mergedFullCount] = fullStart[i]
        fullEnd[mergedFullCount] = fullEnd[i]
        inc(mergedFullCount)
    if fullStart[0] == 0 and fullEnd[0] == height - 1:
      return 0'i64
  for i in 1..<keptCount:
    let keyIdx = byStart[i]
    let keyYs = circleYStart[keyIdx]
    var j = i - 1
    while j >= 0 and circleYStart[byStart[j]] > keyYs:
      byStart[j + 1] = byStart[j]
      dec(j)
    byStart[j + 1] = keyIdx
  var whitePixels: int64 = 0
  var activeCount: int32 = 0
  var nextCircle: int32 = 0
  var fullIdx: int32 = 0
  var wasSkipped = false
  var y = minY
  while y <= maxY:
    if fullIdx < mergedFullCount and y >= fullStart[fullIdx]:
      whitePixels += int64(fullEnd[fullIdx] - y + 1) * int64(width)
      y = fullEnd[fullIdx] + 1
      inc(fullIdx)
      wasSkipped = true
      continue
    if wasSkipped:
      activeCount = 0
      while nextCircle < keptCount and circleYStart[byStart[nextCircle]] <= y:
        inc(nextCircle)
      for k in 0..<nextCircle:
        let idx = byStart[k]
        if circleYEnd[idx] >= y:
          let dy = y - circleY[idx]
          let dx = intSqrt(int64(circleR2[idx] - dy * dy))
          setCircleSpan(idx, width, dx)
          let keyLeft = circleLeft[idx]
          var j = activeCount - 1
          while j >= 0 and circleLeft[activeOrder[j]] > keyLeft:
            activeOrder[j + 1] = activeOrder[j]
            dec(j)
          activeOrder[j + 1] = idx
          inc(activeCount)
      wasSkipped = false
    else:
      var writePos: int32 = 0
      for k in 0..<activeCount:
        let idx = activeOrder[k]
        if circleYEnd[idx] >= y:
          let dy = y - circleY[idx]
          let rem2 = circleR2[idx] - dy * dy
          var dx = circleDx[idx]
          if y <= circleY[idx]:
            while (dx + 1) * (dx + 1) <= rem2:
              inc(dx)
          else:
            while dx * dx > rem2:
              dec(dx)
          setCircleSpan(idx, width, dx)
          activeOrder[writePos] = idx
          inc(writePos)
      activeCount = writePos
      if activeCount == 0 and nextCircle < keptCount:
        let jumpY = circleYStart[byStart[nextCircle]]
        if jumpY > y:
          y = jumpY
          continue
      for i in 1..<activeCount:
        let keyIdx = activeOrder[i]
        let keyLeft = circleLeft[keyIdx]
        var j = i - 1
        while j >= 0 and circleLeft[activeOrder[j]] > keyLeft:
          activeOrder[j + 1] = activeOrder[j]
          dec(j)
        activeOrder[j + 1] = keyIdx
      while nextCircle < keptCount and circleYStart[byStart[nextCircle]] == y:
        let idx = byStart[nextCircle]
        inc(nextCircle)
        let dy = y - circleY[idx]
        let dx = intSqrt(int64(circleR2[idx] - dy * dy))
        setCircleSpan(idx, width, dx)
        let keyLeft = circleLeft[idx]
        var j = activeCount - 1
        while j >= 0 and circleLeft[activeOrder[j]] > keyLeft:
          activeOrder[j + 1] = activeOrder[j]
          dec(j)
        activeOrder[j + 1] = idx
        inc(activeCount)
    if activeCount > 0:
      var curL = circleLeft[activeOrder[0]]
      var curR = circleRight[activeOrder[0]]
      for k in 1..<activeCount:
        let idx = activeOrder[k]
        let nxtL = circleLeft[idx]
        let nxtR = circleRight[idx]
        if nxtL <= curR + 1:
          if nxtR > curR:
            curR = nxtR
        else:
          whitePixels += int64(curR - curL + 1)
          curL = nxtL
          curR = nxtR
      whitePixels += int64(curR - curL + 1)
    inc(y)
  return totalPixels - whitePixels

proc main() =
  readAllInput()
  outputBuffer = newStringOfCap(1 shl 19)
  var testCount: int32
  if not nextInt(testCount):
    return
  for i in 0..<testCount:
    var width: int32
    var height: int32
    var count: int32
    if not nextInt(width):
      break
    discard nextInt(height)
    discard nextInt(count)
    let blackPixels = solveCase(width, height, count)
    appendInt64(outputBuffer, blackPixels)
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushThreshold:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

## Complexity

Let `M = min(w, h)` and `R = max(ri)`.
Sorting and containment pruning take `O(n^2)` time, and merging full-row intervals takes `O(n^2)` time.
Each active circle updates `dx` monotonically, so all `dx` adjustments cost `O(n * M + sum(ri))` time total.

Two distinct left arcs cross at most twice, so stable insertion sort spends `O(n * M + n^2)` time across the sweep.
The total runtime per test case is `O(n * M + n^2 + sum(ri))`.
All global tables hold `O(n)` entries and use only a few kilobytes, plus the input and `256 KB` output buffers.
