{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const lastDigitValue = 57
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const maxVertexCount = 500
const quarterTurnCount = 4

type
  Point = object
    x: int
    y: int

proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos])
    if digitCode >= firstDigitValue and digitCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  return value

proc writeAnswer(outputBuffer: var string, answerText: string) =
  outputBuffer.add answerText
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc readPolygon(
  inputData: string,
  scanPos: var int,
  points: var array[maxVertexCount, Point]
): int =
  let vertexCount = nextInt(inputData, scanPos)
  for i in 0 ..< vertexCount:
    let xCoord = nextInt(inputData, scanPos)
    let yCoord = nextInt(inputData, scanPos)
    points[i] = Point(x: xCoord, y: yCoord)
  return vertexCount

proc sortValues(values: var array[maxVertexCount, int], count: int) =
  var gap = count div 2
  while gap > 0:
    for rightIndex in gap ..< count:
      let currentValue = values[rightIndex]
      var shiftIndex = rightIndex
      while shiftIndex >= gap and values[shiftIndex - gap] > currentValue:
        values[shiftIndex] = values[shiftIndex - gap]
        shiftIndex = shiftIndex - gap
      values[shiftIndex] = currentValue
    gap = gap div 2

proc uniqueSorted(values: var array[maxVertexCount, int], count: int): int =
  if count == 0:
    return 0
  var writeIndex = 1
  for readIndex in 1 ..< count:
    if values[readIndex] != values[writeIndex - 1]:
      values[writeIndex] = values[readIndex]
      inc writeIndex
  return writeIndex

proc findRank(
  sortedValues: array[maxVertexCount, int],
  uniqueCount: int,
  target: int
): int =
  var lowIndex = 0
  var highIndex = uniqueCount - 1
  while lowIndex <= highIndex:
    let midIndex = (lowIndex + highIndex) div 2
    if sortedValues[midIndex] == target:
      return midIndex
    elif sortedValues[midIndex] < target:
      lowIndex = midIndex + 1
    else:
      highIndex = midIndex - 1
  return lowIndex

proc compressPolygon(
  points: var array[maxVertexCount, Point],
  vertexCount: int
) =
  var sortedX: array[maxVertexCount, int]
  var sortedY: array[maxVertexCount, int]
  for i in 0 ..< vertexCount:
    sortedX[i] = points[i].x
    sortedY[i] = points[i].y
  sortValues(sortedX, vertexCount)
  sortValues(sortedY, vertexCount)
  let uniqueCountX = uniqueSorted(sortedX, vertexCount)
  let uniqueCountY = uniqueSorted(sortedY, vertexCount)
  for i in 0 ..< vertexCount:
    points[i].x = findRank(sortedX, uniqueCountX, points[i].x)
    points[i].y = findRank(sortedY, uniqueCountY, points[i].y)

proc findStartIndex(
  points: array[maxVertexCount, Point],
  vertexCount: int
): int =
  var bestIndex = 0
  for i in 1 ..< vertexCount:
    if points[i].y < points[bestIndex].y or
        (points[i].y == points[bestIndex].y and
         points[i].x < points[bestIndex].x):
      bestIndex = i
  return bestIndex

proc rotateClockwise(
  sourcePoints: array[maxVertexCount, Point],
  targetPoints: var array[maxVertexCount, Point],
  vertexCount: int
) =
  let maxGridIndex = vertexCount div 2 - 1
  for i in 0 ..< vertexCount:
    targetPoints[i].x = sourcePoints[i].y
    targetPoints[i].y = maxGridIndex - sourcePoints[i].x

proc samePolygon(
  firstPoints: array[maxVertexCount, Point],
  firstStart: int,
  secondPoints: array[maxVertexCount, Point],
  secondStart: int,
  vertexCount: int
): bool =
  var firstIndex = firstStart
  var secondIndex = secondStart
  for i in 0 ..< vertexCount:
    if firstPoints[firstIndex].x != secondPoints[secondIndex].x or
        firstPoints[firstIndex].y != secondPoints[secondIndex].y:
      return false
    inc firstIndex
    if firstIndex == vertexCount:
      firstIndex = 0
    inc secondIndex
    if secondIndex == vertexCount:
      secondIndex = 0
  return true

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  var firstPoints: array[maxVertexCount, Point]
  var secondPoints: array[maxVertexCount, Point]
  var nextPoints: array[maxVertexCount, Point]
  let firstCount = readPolygon(inputData, scanPos, firstPoints)
  let secondCount = readPolygon(inputData, scanPos, secondPoints)
  var outputBuffer = ""
  if firstCount != secondCount:
    writeAnswer(outputBuffer, "no\n")
  else:
    compressPolygon(firstPoints, firstCount)
    compressPolygon(secondPoints, secondCount)
    let firstStart = findStartIndex(firstPoints, firstCount)
    var matched = false
    for turnIndex in 0 ..< quarterTurnCount:
      let secondStart = findStartIndex(secondPoints, secondCount)
      if samePolygon(firstPoints, firstStart, secondPoints, secondStart, firstCount):
        matched = true
        break
      if turnIndex + 1 < quarterTurnCount:
        rotateClockwise(secondPoints, nextPoints, secondCount)
        for i in 0 ..< secondCount:
          secondPoints[i] = nextPoints[i]
    if matched:
      writeAnswer(outputBuffer, "yes\n")
    else:
      writeAnswer(outputBuffer, "no\n")
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
