{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type
  Point = object
    x: int64
    y: int64

proc nextInt(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and ((inputData[scanPos] < '0' or inputData[scanPos] > '9') and inputData[scanPos] != '-'):
    scanPos += 1
  var negative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    negative = true
    scanPos += 1
  var value = 0.int64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  if negative:
    return -value
  return value

proc comparePoint(leftPoint, rightPoint: Point): int =
  if leftPoint.x < rightPoint.x: return -1
  if leftPoint.x > rightPoint.x: return 1
  if leftPoint.y < rightPoint.y: return -1
  if leftPoint.y > rightPoint.y: return 1
  return 0

proc cross(origin, firstPoint, secondPoint: Point): int64 =
  return (firstPoint.x - origin.x) * (secondPoint.y - origin.y) -
         (firstPoint.y - origin.y) * (secondPoint.x - origin.x)

proc distanceSquared(leftPoint, rightPoint: Point): int64 =
  let deltaX = leftPoint.x - rightPoint.x
  let deltaY = leftPoint.y - rightPoint.y
  return deltaX * deltaX + deltaY * deltaY

proc convexHull(points: seq[Point]): seq[Point] =
  if points.len == 1:
    var single: seq[Point]
    single.add points[0]
    return single
  var hull = newSeq[Point](points.len * 2)
  var lowerSize = 0
  for pointIndex in 0 .. points.len - 1:
    let current = points[pointIndex]
    while lowerSize >= 2 and cross(hull[lowerSize - 2], hull[lowerSize - 1], current) <= 0:
      lowerSize -= 1
    hull[lowerSize] = current
    lowerSize += 1
  var upperSize = lowerSize
  for pointIndex in countdown(points.len - 2, 0):
    let current = points[pointIndex]
    while upperSize > lowerSize and cross(hull[upperSize - 2], hull[upperSize - 1], current) <= 0:
      upperSize -= 1
    hull[upperSize] = current
    upperSize += 1
  hull.setLen upperSize - 1
  return hull

proc diameter(hull: seq[Point]): int64 =
  let hullCount = hull.len
  if hullCount == 1:
    return 0
  if hullCount == 2:
    return distanceSquared(hull[0], hull[1])
  var best = 0.int64
  var antipodal = 1
  for vertex in 0 .. hullCount - 1:
    let nextVertex = (vertex + 1) mod hullCount
    while abs(cross(hull[vertex], hull[nextVertex], hull[(antipodal + 1) mod hullCount])) >
          abs(cross(hull[vertex], hull[nextVertex], hull[antipodal])):
      antipodal = (antipodal + 1) mod hullCount
    best = max(best, distanceSquared(hull[vertex], hull[antipodal]))
    best = max(best, distanceSquared(hull[nextVertex], hull[antipodal]))
  return best

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
let caseCount = int(nextInt(inputData, scanPos))
for _ in 1 .. caseCount:
  let pointCount = int(nextInt(inputData, scanPos))
  var points: seq[Point]
  for pointIndex in 0 .. pointCount - 1:
    let coordinateX = nextInt(inputData, scanPos)
    let coordinateY = nextInt(inputData, scanPos)
    points.add Point(x: coordinateX, y: coordinateY)
  sort(points, comparePoint)
  let answer = diameter(convexHull(points))
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
