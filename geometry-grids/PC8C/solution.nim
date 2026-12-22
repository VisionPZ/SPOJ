{.push checks: off.}
{.passC: "-O3".}
import math

const bigDistance = 1e18

type Point = tuple[x, y: int]

var
  inputData: string
  scanPos: int
  outputBuffer: string

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
        (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc orientation(ax, ay, bx, by, cx, cy: int): int =
  let value = (int64(bx) - int64(ax)) * (int64(cy) - int64(ay)) -
              (int64(by) - int64(ay)) * (int64(cx) - int64(ax))
  if value > 0: 1
  elif value < 0: -1
  else: 0

proc onSegment(ax, ay, bx, by, cx, cy: int): bool =
  min(ax, bx) <= cx and cx <= max(ax, bx) and
    min(ay, by) <= cy and cy <= max(ay, by)

proc segmentsIntersect(ax, ay, bx, by, cx, cy, dx, dy: int): bool =
  let first = orientation(ax, ay, bx, by, cx, cy)
  let second = orientation(ax, ay, bx, by, dx, dy)
  let third = orientation(cx, cy, dx, dy, ax, ay)
  let fourth = orientation(cx, cy, dx, dy, bx, by)
  if first * second < 0 and third * fourth < 0:
    return true
  if first == 0 and onSegment(ax, ay, bx, by, cx, cy): return true
  if second == 0 and onSegment(ax, ay, bx, by, dx, dy): return true
  if third == 0 and onSegment(cx, cy, dx, dy, ax, ay): return true
  if fourth == 0 and onSegment(cx, cy, dx, dy, bx, by): return true
  false

proc pointSegmentDistance(px, py, ax, ay, bx, by: int): float =
  let edgeX = float(bx - ax)
  let edgeY = float(by - ay)
  let lengthSq = edgeX * edgeX + edgeY * edgeY
  var along = 0.0
  if lengthSq > 0.0:
    along = (float(px - ax) * edgeX + float(py - ay) * edgeY) / lengthSq
    if along < 0.0: along = 0.0
    elif along > 1.0: along = 1.0
  let closestX = float(ax) + along * edgeX
  let closestY = float(ay) + along * edgeY
  let offsetX = float(px) - closestX
  let offsetY = float(py) - closestY
  sqrt(offsetX * offsetX + offsetY * offsetY)

proc segmentDistance(ax, ay, bx, by, cx, cy, dx, dy: int): float =
  if segmentsIntersect(ax, ay, bx, by, cx, cy, dx, dy):
    return 0.0
  var smallestGap = pointSegmentDistance(ax, ay, cx, cy, dx, dy)
  let fromSecondEnd = pointSegmentDistance(bx, by, cx, cy, dx, dy)
  if fromSecondEnd < smallestGap: smallestGap = fromSecondEnd
  let fromThirdEnd = pointSegmentDistance(cx, cy, ax, ay, bx, by)
  if fromThirdEnd < smallestGap: smallestGap = fromThirdEnd
  let fromFourthEnd = pointSegmentDistance(dx, dy, ax, ay, bx, by)
  if fromFourthEnd < smallestGap: smallestGap = fromFourthEnd
  smallestGap

proc polygonDistance(first, second: seq[Point]): float =
  var smallestGap = bigDistance
  let firstCount = first.len
  let secondCount = second.len
  for firstIndex in 0..<firstCount:
    let firstStart = first[firstIndex]
    let firstEnd = first[(firstIndex + 1) mod firstCount]
    for secondIndex in 0..<secondCount:
      let secondStart = second[secondIndex]
      let secondEnd = second[(secondIndex + 1) mod secondCount]
      let gap = segmentDistance(firstStart.x, firstStart.y, firstEnd.x, firstEnd.y,
                                secondStart.x, secondStart.y, secondEnd.x, secondEnd.y)
      if gap < smallestGap: smallestGap = gap
  smallestGap

proc pointPolygonDistance(px, py: int, polygon: seq[Point]): float =
  var smallestGap = bigDistance
  let count = polygon.len
  for index in 0..<count:
    let edgeStart = polygon[index]
    let edgeEnd = polygon[(index + 1) mod count]
    let gap = pointSegmentDistance(px, py, edgeStart.x, edgeStart.y, edgeEnd.x, edgeEnd.y)
    if gap < smallestGap: smallestGap = gap
  smallestGap

proc formatTwo(value: float): string =
  let cents = int(floor(value * 100.0 + 0.5 + 1e-9))
  let whole = cents div 100
  let fraction = cents mod 100
  result = $whole & "."
  if fraction < 10: result.add '0'
  result.add $fraction

proc appendAnswer(value: float, possible: bool) =
  if not possible:
    outputBuffer.add "impossible"
  else:
    outputBuffer.add formatTwo(value)
  outputBuffer.add '\n'

proc main() =
  var inputLine: string
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  while true:
    let tunnelWidth = nextInt()
    let obstacleCount = nextInt()
    if tunnelWidth == 0 and obstacleCount == 0:
      break
    var polygons: seq[seq[Point]] = @[]
    var topMost: seq[int] = @[]
    var bottomMost: seq[int] = @[]
    for obstacleIndex in 0..<obstacleCount:
      let vertexCount = nextInt()
      var polygon: seq[Point] = @[]
      var highest = -1000000
      var lowest = 1000000
      for vertexIndex in 0..<vertexCount:
        let x = nextInt()
        let y = nextInt()
        polygon.add (x: x, y: y)
        if y > highest: highest = y
        if y < lowest: lowest = y
      polygons.add polygon
      topMost.add highest
      bottomMost.add lowest
    let topIndex = obstacleCount
    let bottomIndex = obstacleCount + 1
    let nodeCount = obstacleCount + 2
    let halfWidth = float(tunnelWidth) / 2.0
    var weights = newSeq[float](nodeCount * nodeCount)
    for first in 0..<obstacleCount:
      for second in (first + 1)..<obstacleCount:
        let gap = polygonDistance(polygons[first], polygons[second]) / 2.0
        weights[first * nodeCount + second] = gap
        weights[second * nodeCount + first] = gap
      let toTop = (halfWidth - float(topMost[first])) / 2.0
      let toBottom = (float(bottomMost[first]) + halfWidth) / 2.0
      weights[first * nodeCount + topIndex] = toTop
      weights[topIndex * nodeCount + first] = toTop
      weights[first * nodeCount + bottomIndex] = toBottom
      weights[bottomIndex * nodeCount + first] = toBottom
    weights[topIndex * nodeCount + bottomIndex] = halfWidth
    weights[bottomIndex * nodeCount + topIndex] = halfWidth
    var bestTo = newSeq[float](nodeCount)
    for node in 0..<nodeCount: bestTo[node] = bigDistance
    var visited = newSeq[bool](nodeCount)
    bestTo[topIndex] = 0.0
    for step in 0..<nodeCount:
      var current = -1
      var currentBest = bigDistance
      for node in 0..<nodeCount:
        if not visited[node] and bestTo[node] < currentBest:
          currentBest = bestTo[node]
          current = node
      if current < 0: break
      visited[current] = true
      for next in 0..<nodeCount:
        if not visited[next]:
          let edge = weights[current * nodeCount + next]
          let candidate = max(bestTo[current], edge)
          if candidate < bestTo[next]:
            bestTo[next] = candidate
    var startDistance = bigDistance
    for polygon in polygons:
      let gap = pointPolygonDistance(0, 0, polygon)
      if gap < startDistance: startDistance = gap
    let barrier = bestTo[bottomIndex]
    let answer = min(barrier, startDistance)
    appendAnswer(answer, barrier > 0.0)

main()
stdout.write outputBuffer
