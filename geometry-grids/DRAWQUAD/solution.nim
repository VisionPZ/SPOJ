{.push checks: off.}
{.passC: "-O3".}

import algorithm

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0
var inputExhausted = false

proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    inputExhausted = true
    return 0
  var sign = 1'i64
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

var outputBuffer = ""
var pointX: seq[int64] = @[]
var pointY: seq[int64] = @[]
var hullX: seq[int64] = @[]
var hullY: seq[int64] = @[]

proc turn(origin, first, second: int): int64 =
  (pointX[first] - pointX[origin]) * (pointY[second] - pointY[origin]) -
  (pointY[first] - pointY[origin]) * (pointX[second] - pointX[origin])

proc buildHull(pointCount: int): int =
  hullX.setLen(0)
  hullY.setLen(0)
  var order = newSeq[int](pointCount)
  for index in 0..<pointCount:
    order[index] = index
  order.sort(proc (left, right: int): int =
    if pointX[left] != pointX[right]:
      (if pointX[left] < pointX[right]: -1 else: 1)
    elif pointY[left] != pointY[right]:
      (if pointY[left] < pointY[right]: -1 else: 1)
    else:
      0)
  var lower = newSeq[int](0)
  for position in 0..<pointCount:
    let current = order[position]
    while lower.len >= 2 and turn(lower[^2], lower[^1], current) <= 0:
      discard lower.pop()
    lower.add current
  var upper = newSeq[int](0)
  for position in countdown(pointCount - 1, 0):
    let current = order[position]
    while upper.len >= 2 and turn(upper[^2], upper[^1], current) <= 0:
      discard upper.pop()
    upper.add current
  for index in 0..<lower.len - 1:
    hullX.add pointX[lower[index]]
    hullY.add pointY[lower[index]]
  for index in 0..<upper.len - 1:
    hullX.add pointX[upper[index]]
    hullY.add pointY[upper[index]]
  hullX.len

proc triangleTwiceArea(ax, ay, bx, by, cx, cy: int64): int64 =
  (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

proc maxQuadrilateral(hullCount: int): int64 =
  var px = newSeq[int64](2 * hullCount)
  var py = newSeq[int64](2 * hullCount)
  for index in 0..<2 * hullCount:
    px[index] = hullX[index mod hullCount]
    py[index] = hullY[index mod hullCount]
  var best = 0'i64
  for first in 0..<hullCount:
    var left = first + 1
    var right = first + 3
    for second in first + 2..first + hullCount - 2:
      while left + 1 < second and
            triangleTwiceArea(px[first], py[first], px[left + 1], py[left + 1], px[second], py[second]) >=
            triangleTwiceArea(px[first], py[first], px[left], py[left], px[second], py[second]):
        inc left
      if right <= second:
        right = second + 1
      while right + 1 < first + hullCount and
            triangleTwiceArea(px[first], py[first], px[second], py[second], px[right + 1], py[right + 1]) >=
            triangleTwiceArea(px[first], py[first], px[second], py[second], px[right], py[right]):
        inc right
      let candidate =
        triangleTwiceArea(px[first], py[first], px[left], py[left], px[second], py[second]) +
        triangleTwiceArea(px[first], py[first], px[second], py[second], px[right], py[right])
      if candidate > best:
        best = candidate
  best

proc maxQuadrilateralTriangleHull(pointCount, hullCount: int): int64 =
  var best = 0'i64
  for first in 0..<pointCount:
    let ax = pointX[first]
    let ay = pointY[first]
    for second in first + 1..<pointCount:
      let deltaX = pointX[second] - ax
      let deltaY = pointY[second] - ay
      var maxCross = low(int64)
      var minCross = high(int64)
      for corner in 0..<hullCount:
        let crossValue = deltaX * (hullY[corner] - ay) - deltaY * (hullX[corner] - ax)
        if crossValue > maxCross:
          maxCross = crossValue
        if crossValue < minCross:
          minCross = crossValue
      if maxCross > 0 and minCross < 0:
        let candidate = maxCross - minCross
        if candidate > best:
          best = candidate
  best

while true:
  let pointCount = int(nextInt())
  if inputExhausted or pointCount == -1:
    break
  pointX.setLen(pointCount)
  pointY.setLen(pointCount)
  for index in 0..<pointCount:
    pointX[index] = nextInt()
    pointY[index] = nextInt()

  let hullCount = buildHull(pointCount)
  var bestTwiceArea = 0'i64
  if hullCount >= 4:
    bestTwiceArea = maxQuadrilateral(hullCount)
  else:
    bestTwiceArea = maxQuadrilateralTriangleHull(pointCount, hullCount)

  outputBuffer.add $((bestTwiceArea div 2))
  if (bestTwiceArea mod 2) == 1:
    outputBuffer.add ".5"
  else:
    outputBuffer.add ".0"
  outputBuffer.add '\n'

stdout.write outputBuffer
