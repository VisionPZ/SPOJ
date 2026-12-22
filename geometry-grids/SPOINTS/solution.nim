{.push checks: off.}
{.passC: "-O3".}

import algorithm

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

type
  Point = object
    x: int64
    y: int64

proc hasNextInt(buffer: string, scanPos: var int): bool =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  return scanPos < totalLength

proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc comparePoints(firstPoint, secondPoint: Point): int =
  if firstPoint.x != secondPoint.x:
    if firstPoint.x < secondPoint.x:
      return -1
    return 1
  if firstPoint.y < secondPoint.y:
    return -1
  if firstPoint.y > secondPoint.y:
    return 1
  return 0

proc crossProduct(origin, firstPoint, secondPoint: Point): int64 =
  result = (firstPoint.x - origin.x) * (secondPoint.y - origin.y) -
           (firstPoint.y - origin.y) * (secondPoint.x - origin.x)

proc onSegment(segStart, segEnd, query: Point): bool =
  if crossProduct(segStart, segEnd, query) != 0:
    return false
  let minX = min(segStart.x, segEnd.x)
  let maxX = max(segStart.x, segEnd.x)
  let minY = min(segStart.y, segEnd.y)
  let maxY = max(segStart.y, segEnd.y)
  result = query.x >= minX and query.x <= maxX and query.y >= minY and query.y <= maxY

proc hasOppositeSigns(firstValue, secondValue: int64): bool =
  result = (firstValue > 0 and secondValue < 0) or (firstValue < 0 and secondValue > 0)

proc segmentsIntersect(firstStart, firstEnd, secondStart, secondEnd: Point): bool =
  let firstSideA = crossProduct(firstStart, firstEnd, secondStart)
  let firstSideB = crossProduct(firstStart, firstEnd, secondEnd)
  let secondSideA = crossProduct(secondStart, secondEnd, firstStart)
  let secondSideB = crossProduct(secondStart, secondEnd, firstEnd)
  if hasOppositeSigns(firstSideA, firstSideB) and hasOppositeSigns(secondSideA, secondSideB):
    return true
  if firstSideA == 0 and onSegment(firstStart, firstEnd, secondStart):
    return true
  if firstSideB == 0 and onSegment(firstStart, firstEnd, secondEnd):
    return true
  if secondSideA == 0 and onSegment(secondStart, secondEnd, firstStart):
    return true
  if secondSideB == 0 and onSegment(secondStart, secondEnd, firstEnd):
    return true
  result = false

proc buildConvexHull(points: var seq[Point], pointCount: int): seq[Point] =
  points.setLen(pointCount)
  sort(points, comparePoints)
  var uniquePoints = newSeqOfCap[Point](pointCount)
  for i in 0 ..< pointCount:
    let current = points[i]
    if uniquePoints.len == 0 or
       current.x != uniquePoints[uniquePoints.len - 1].x or
       current.y != uniquePoints[uniquePoints.len - 1].y:
      uniquePoints.add current
  if uniquePoints.len <= 2:
    return uniquePoints
  var hull = newSeqOfCap[Point](uniquePoints.len + 1)
  for i in 0 ..< uniquePoints.len:
    let current = uniquePoints[i]
    while hull.len >= 2 and crossProduct(hull[hull.len - 2], hull[hull.len - 1], current) <= 0:
      hull.setLen(hull.len - 1)
    hull.add current
  let lowerLimit = hull.len + 1
  for step in 0 ..< uniquePoints.len - 1:
    let current = uniquePoints[uniquePoints.len - 2 - step]
    while hull.len >= lowerLimit and crossProduct(hull[hull.len - 2], hull[hull.len - 1], current) <= 0:
      hull.setLen(hull.len - 1)
    hull.add current
  hull.setLen(hull.len - 1)
  result = hull

proc pointInHull(query: Point, hull: seq[Point]): bool =
  if hull.len == 1:
    return query.x == hull[0].x and query.y == hull[0].y
  if hull.len == 2:
    return onSegment(hull[0], hull[1], query)
  for i in 0 ..< hull.len:
    let nextIndex = (i + 1) mod hull.len
    if crossProduct(hull[i], hull[nextIndex], query) < 0:
      return false
  result = true

proc edgeCountOf(hull: seq[Point]): int =
  if hull.len <= 1:
    return 0
  if hull.len == 2:
    return 1
  result = hull.len

proc hullsIntersect(blackHull, whiteHull: seq[Point]): bool =
  for i in 0 ..< blackHull.len:
    if pointInHull(blackHull[i], whiteHull):
      return true
  for i in 0 ..< whiteHull.len:
    if pointInHull(whiteHull[i], blackHull):
      return true
  let blackEdgeCount = edgeCountOf(blackHull)
  let whiteEdgeCount = edgeCountOf(whiteHull)
  for blackEdge in 0 ..< blackEdgeCount:
    let blackStart = blackHull[blackEdge]
    let blackEnd = blackHull[(blackEdge + 1) mod blackHull.len]
    for whiteEdge in 0 ..< whiteEdgeCount:
      let whiteStart = whiteHull[whiteEdge]
      let whiteEnd = whiteHull[(whiteEdge + 1) mod whiteHull.len]
      if segmentsIntersect(blackStart, blackEnd, whiteStart, whiteEnd):
        return true
  result = false

proc solve() =
  var inputData = newStringOfCap(1 shl 16)
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  var scanPos = 0
  var blackPoints = newSeq[Point](100)
  var whitePoints = newSeq[Point](100)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  while hasNextInt(inputData, scanPos):
    let blackCount = nextInt(inputData, scanPos)
    let whiteCount = nextInt(inputData, scanPos)
    if blackCount == 0 and whiteCount == 0:
      break
    blackPoints.setLen(blackCount)
    for i in 0 ..< blackCount:
      let x = int64(nextInt(inputData, scanPos))
      let y = int64(nextInt(inputData, scanPos))
      blackPoints[i] = Point(x: x, y: y)
    whitePoints.setLen(whiteCount)
    for i in 0 ..< whiteCount:
      let x = int64(nextInt(inputData, scanPos))
      let y = int64(nextInt(inputData, scanPos))
      whitePoints[i] = Point(x: x, y: y)
    let blackHull = buildConvexHull(blackPoints, blackCount)
    let whiteHull = buildConvexHull(whitePoints, whiteCount)
    if hullsIntersect(blackHull, whiteHull):
      outputBuffer.add "NO\n"
    else:
      outputBuffer.add "YES\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
