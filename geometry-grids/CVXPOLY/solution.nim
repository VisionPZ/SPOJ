{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const polygonModulus = 1234567

type
  PlanePoint = object
    pointX: int64
    pointY: int64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  if negative:
    return -value
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc pointBefore(first: PlanePoint, second: PlanePoint): bool =
  if first.pointY != second.pointY:
    return first.pointY < second.pointY
  return first.pointX < second.pointX

proc sortPointsByPosition(points: var seq[PlanePoint]) =
  for index in 1 .. points.len - 1:
    let carried = points[index]
    var prior = index - 1
    while prior >= 0 and pointBefore(carried, points[prior]):
      points[prior + 1] = points[prior]
      prior -= 1
    points[prior + 1] = carried

proc angleBefore(pivot: PlanePoint, first: PlanePoint, second: PlanePoint): bool =
  let firstX = first.pointX - pivot.pointX
  let firstY = first.pointY - pivot.pointY
  let secondX = second.pointX - pivot.pointX
  let secondY = second.pointY - pivot.pointY
  let turn = firstX * secondY - firstY * secondX
  return turn > 0

proc sortPointsByAngle(pivot: PlanePoint, points: var seq[PlanePoint]) =
  for index in 1 .. points.len - 1:
    let carried = points[index]
    var prior = index - 1
    while prior >= 0 and angleBefore(pivot, carried, points[prior]):
      points[prior + 1] = points[prior]
      prior -= 1
    points[prior + 1] = carried

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let pointCount = nextInt(inputData, scanPos)
  var points = newSeq[PlanePoint](pointCount)
  for pointIndex in 0 .. pointCount - 1:
    points[pointIndex].pointX = int64(nextInt(inputData, scanPos))
    points[pointIndex].pointY = int64(nextInt(inputData, scanPos))
  sortPointsByPosition(points)
  var chainCounts = newSeq[int](pointCount * pointCount)
  var upperPoints = newSeq[PlanePoint]()
  var upperXs = newSeq[int64]()
  var upperYs = newSeq[int64]()
  var convexCount: int64 = 0
  for pivotIndex in 0 .. pointCount - 1:
    let pivot = points[pivotIndex]
    upperPoints.setLen 0
    for laterIndex in pivotIndex + 1 .. pointCount - 1:
      upperPoints.add points[laterIndex]
    sortPointsByAngle(pivot, upperPoints)
    let upperCount = upperPoints.len
    if upperCount < 2:
      continue
    upperXs.setLen upperCount
    upperYs.setLen upperCount
    for copyIndex in 0 .. upperCount - 1:
      upperXs[copyIndex] = upperPoints[copyIndex].pointX
      upperYs[copyIndex] = upperPoints[copyIndex].pointY
    for emptyIndex in 0 .. upperCount * upperCount - 1:
      chainCounts[emptyIndex] = 0
    for lastIndex in 0 .. upperCount - 1:
      let targetX = upperXs[lastIndex]
      let targetY = upperYs[lastIndex]
      for nextIndex in 0 .. lastIndex - 1:
        let nextX = upperXs[nextIndex]
        let nextY = upperYs[nextIndex]
        let outgoingX = targetX - nextX
        let outgoingY = targetY - nextY
        var chainTotal: int64 = 1
        var sourceIndex = nextIndex * upperCount
        for earlierIndex in 0 .. nextIndex - 1:
          let turn = (nextX - upperXs[earlierIndex]) * outgoingY -
                     (nextY - upperYs[earlierIndex]) * outgoingX
          if turn > 0:
            chainTotal += int64(chainCounts[sourceIndex])
          sourceIndex += 1
        let reducedCount = int(chainTotal mod int64(polygonModulus))
        chainCounts[lastIndex * upperCount + nextIndex] = reducedCount
        convexCount += int64(reducedCount)
  appendOutput($(convexCount mod int64(polygonModulus)) & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
