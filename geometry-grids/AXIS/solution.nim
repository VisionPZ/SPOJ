import algorithm
import math

{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc gcdValue(left, right: int64): int64 =
  var a = left
  var b = right
  if a < 0: a = -a
  if b < 0: b = -b
  while b != 0:
    let remainder = a mod b
    a = b
    b = remainder
  a

var pointX = newSeq[int64](1000)
var pointY = newSeq[int64](1000)
var sortedX = newSeq[int64](1000)
var sortedY = newSeq[int64](1000)
var directionX = newSeq[int64](1000)
var directionY = newSeq[int64](1000)

proc comparePoint(left, right: int): int =
  if pointX[left] != pointX[right]:
    return if pointX[left] < pointX[right]: -1 else: 1
  if pointY[left] != pointY[right]:
    return if pointY[left] < pointY[right]: -1 else: 1
  0

proc containsPoint(x, y: int64, count: int): bool =
  var low = 0
  var high = count
  while low < high:
    let middle = (low + high) shr 1
    if sortedX[middle] < x or (sortedX[middle] == x and sortedY[middle] < y):
      low = middle + 1
    else:
      high = middle
  low < count and sortedX[low] == x and sortedY[low] == y

proc isAxis(dx, dy: int64, count: int): bool =
  let norm = dx * dx + dy * dy
  for index in 0..<count:
    let vx = pointX[index]
    let vy = pointY[index]
    let dot = vx * dx + vy * dy
    let scale = 2.0 * float64(dot) / float64(norm)
    let qx = int64(round(scale * float64(dx) - float64(vx)))
    let qy = int64(round(scale * float64(dy) - float64(vy)))
    if (vx + qx) * dy != (vy + qy) * dx:
      return false
    if (vx - qx) * dx + (vy - qy) * dy != 0:
      return false
    if not containsPoint(qx, qy, count):
      return false
  true

var outputBuffer = ""
var pointCount = nextInt()
while pointCount != -1:
  var sumX: int64 = 0
  var sumY: int64 = 0
  for index in 0..<pointCount:
    let x = int64(nextInt())
    let y = int64(nextInt())
    pointX[index] = x
    pointY[index] = y
    sumX += x
    sumY += y
  for index in 0..<pointCount:
    pointX[index] = pointX[index] * int64(pointCount) - sumX
    pointY[index] = pointY[index] * int64(pointCount) - sumY
  var order = newSeq[int](pointCount)
  for index in 0..<pointCount:
    order[index] = index
  sort(order, comparePoint)
  for rank in 0..<pointCount:
    sortedX[rank] = pointX[order[rank]]
    sortedY[rank] = pointY[order[rank]]
  var farthestSquared: int64 = -1
  var farthestIndex = 0
  for index in 0..<pointCount:
    let squared = pointX[index] * pointX[index] + pointY[index] * pointY[index]
    if squared > farthestSquared:
      farthestSquared = squared
      farthestIndex = index
  var directionCount = 0
  var foundAxis = false
  for index in 0..<pointCount:
    if pointX[index] * pointX[index] + pointY[index] * pointY[index] != farthestSquared:
      continue
    var dx: int64
    var dy: int64
    if index == farthestIndex:
      dx = pointX[index]
      dy = pointY[index]
      if dx == 0 and dy == 0:
        continue
    else:
      dx = pointY[farthestIndex] - pointY[index]
      dy = pointX[index] - pointX[farthestIndex]
    let divisor = gcdValue(dx, dy)
    if divisor != 0:
      dx = dx div divisor
      dy = dy div divisor
    if dx < 0 or (dx == 0 and dy < 0):
      dx = -dx
      dy = -dy
    var seen = false
    for known in 0..<directionCount:
      if directionX[known] == dx and directionY[known] == dy:
        seen = true
        break
    if seen:
      continue
    directionX[directionCount] = dx
    directionY[directionCount] = dy
    inc directionCount
    if isAxis(dx, dy, pointCount):
      foundAxis = true
      break
  if foundAxis:
    outputBuffer.add "Y\n"
  else:
    outputBuffer.add "N\n"
  pointCount = nextInt()
stdout.write outputBuffer
