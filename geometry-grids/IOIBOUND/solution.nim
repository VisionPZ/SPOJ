{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var chunkBuffer: string
chunkBuffer.setLen(1 shl 20)
while true:
  let got = readBuffer(stdin, addr chunkBuffer[0], chunkBuffer.len)
  if got <= 0:
    break
  inputData.add chunkBuffer[0 ..< got]

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

let fenceSize = nextInt()
let rockCount = nextInt()
let farmerX = nextInt()
let farmerY = nextInt()
let postCount = 4 * fenceSize
let startIndex = fenceSize + farmerY

proc halfOf(deltaX, deltaY: int): int =
  if deltaY > 0 or (deltaY == 0 and deltaX > 0): 0 else: 1

proc postDeltaX(postIndex: int): int =
  if postIndex <= fenceSize:
    postIndex - farmerX
  elif postIndex <= 2 * fenceSize:
    fenceSize - farmerX
  elif postIndex <= 3 * fenceSize:
    3 * fenceSize - postIndex - farmerX
  else:
    -farmerX

proc postDeltaY(postIndex: int): int =
  if postIndex <= fenceSize:
    -farmerY
  elif postIndex <= 2 * fenceSize:
    postIndex - fenceSize - farmerY
  elif postIndex <= 3 * fenceSize:
    fenceSize - farmerY
  else:
    4 * fenceSize - postIndex - farmerY

proc comparePost(rank, directionX, directionY, directionHalf: int): int =
  var postIndex = startIndex + rank
  if postIndex >= postCount:
    postIndex -= postCount
  let deltaX = postDeltaX(postIndex)
  let deltaY = postDeltaY(postIndex)
  let postHalf = halfOf(deltaX, deltaY)
  if postHalf != directionHalf:
    return (if postHalf < directionHalf: -1 else: 1)
  let cross = deltaX * directionY - deltaY * directionX
  if cross > 0: -1
  elif cross < 0: 1
  else: 0

proc lowerBound(directionX, directionY, directionHalf: int): int =
  var lo = 0
  var hi = postCount
  while lo < hi:
    let mid = (lo + hi) shr 1
    if comparePost(mid, directionX, directionY, directionHalf) < 0:
      lo = mid + 1
    else:
      hi = mid
  lo

proc upperBound(directionX, directionY, directionHalf: int): int =
  var lo = 0
  var hi = postCount
  while lo < hi:
    let mid = (lo + hi) shr 1
    if comparePost(mid, directionX, directionY, directionHalf) <= 0:
      lo = mid + 1
    else:
      hi = mid
  lo

var intervals: seq[(int, int)] = @[]

for rock in 0..<rockCount:
  let vertexCount = nextInt()
  var vertexX: array[20, int]
  var vertexY: array[20, int]
  for vertex in 0..<vertexCount:
    let rawX = nextInt()
    let rawY = nextInt()
    vertexX[vertex] = rawX - farmerX
    vertexY[vertex] = rawY - farmerY
  var coneStartX = vertexX[0]
  var coneStartY = vertexY[0]
  var coneEndX = vertexX[0]
  var coneEndY = vertexY[0]
  for vertex in 1..<vertexCount:
    if coneStartX * vertexY[vertex] - coneStartY * vertexX[vertex] < 0:
      coneStartX = vertexX[vertex]
      coneStartY = vertexY[vertex]
    if vertexX[vertex] * coneEndY - vertexY[vertex] * coneEndX < 0:
      coneEndX = vertexX[vertex]
      coneEndY = vertexY[vertex]
  let lo = lowerBound(coneStartX, coneStartY, halfOf(coneStartX, coneStartY))
  let hi = upperBound(coneEndX, coneEndY, halfOf(coneEndX, coneEndY))
  var length = hi - lo
  if length < 0:
    length += postCount
  if length > 0:
    var intervalStart = startIndex + lo
    if intervalStart >= postCount:
      intervalStart -= postCount
    if intervalStart + length <= postCount:
      intervals.add (intervalStart, intervalStart + length)
    else:
      intervals.add (intervalStart, postCount)
      intervals.add (0, intervalStart + length - postCount)

proc compareInterval(a, b: (int, int)): int =
  if a[0] < b[0]: -1
  elif a[0] > b[0]: 1
  else: 0

import algorithm
sort(intervals, compareInterval)

var coveredCount = 0
var currentStart = -1
var currentEnd = -1
for interval in intervals:
  if currentStart < 0:
    currentStart = interval[0]
    currentEnd = interval[1]
  elif interval[0] <= currentEnd:
    if interval[1] > currentEnd:
      currentEnd = interval[1]
  else:
    coveredCount += currentEnd - currentStart
    currentStart = interval[0]
    currentEnd = interval[1]
if currentStart >= 0:
  coveredCount += currentEnd - currentStart

stdout.write($(postCount - coveredCount))
stdout.write('\n')
