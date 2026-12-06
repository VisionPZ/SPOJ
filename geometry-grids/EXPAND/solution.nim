{.passC: "-O3".}
{.push checks: off.}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, position: var int): int =
  while position < data.len and (data[position] < '0' or data[position] > '9'):
    position += 1
  var value = 0
  while position < data.len and data[position] >= '0' and data[position] <= '9':
    value = value * 10 + int(data[position]) - firstDigitValue
    position += 1
  return value

var outputBuffer = ""

proc ensureFlush() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc writeInt(value: int) =
  if value == 0:
    outputBuffer.add '0'
    ensureFlush()
    return
  var number = value
  var digits: array[10, char]
  var digitCount = 0
  while number > 0:
    digits[digitCount] = char(firstDigitValue + number mod 10)
    number = number div 10
    digitCount += 1
  for index in countdown(digitCount - 1, 0):
    outputBuffer.add digits[index]
  ensureFlush()

import algorithm

type Rectangle = object
  x1: int
  y1: int
  x2: int
  y2: int

type Edge = object
  coordinate: int
  lo: int
  hi: int
  rectIndex: int

proc edgeCompare(left, right: Edge): int =
  if left.coordinate < right.coordinate: return -1
  if left.coordinate > right.coordinate: return 1
  if left.lo < right.lo: return -1
  if left.lo > right.lo: return 1
  if left.hi < right.hi: return -1
  if left.hi > right.hi: return 1
  return 0

var rectCount = 0
var rects: seq[Rectangle] = @[]
var canExpand: seq[bool] = @[]
var edgeList: seq[Edge] = @[]

proc markAxisTouches(useXAxis: bool) =
  edgeList.setLen(rectCount * 2)
  for i in 0..<rectCount:
    if useXAxis:
      edgeList[i * 2] = Edge(coordinate: rects[i].x1, lo: rects[i].y1,
                             hi: rects[i].y2, rectIndex: i)
      edgeList[i * 2 + 1] = Edge(coordinate: rects[i].x2, lo: rects[i].y1,
                                 hi: rects[i].y2, rectIndex: i)
    else:
      edgeList[i * 2] = Edge(coordinate: rects[i].y1, lo: rects[i].x1,
                             hi: rects[i].x2, rectIndex: i)
      edgeList[i * 2 + 1] = Edge(coordinate: rects[i].y2, lo: rects[i].x1,
                                 hi: rects[i].x2, rectIndex: i)
  edgeList.sort(edgeCompare)
  var index = 0
  while index < edgeList.len:
    let coordinate = edgeList[index].coordinate
    var highestEnd = -1
    var highestIndex = -1
    while index < edgeList.len and edgeList[index].coordinate == coordinate:
      let edge = edgeList[index]
      if highestIndex >= 0 and edge.lo <= highestEnd:
        canExpand[edge.rectIndex] = false
        canExpand[highestIndex] = false
      if edge.hi > highestEnd:
        highestEnd = edge.hi
        highestIndex = edge.rectIndex
      index += 1

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  rectCount = nextInt(inputData, scanPos)
  rects.setLen(rectCount)
  canExpand.setLen(rectCount)
  for i in 0..<rectCount:
    let x1 = nextInt(inputData, scanPos)
    let y1 = nextInt(inputData, scanPos)
    let x2 = nextInt(inputData, scanPos)
    let y2 = nextInt(inputData, scanPos)
    rects[i] = Rectangle(x1: x1, y1: y1, x2: x2, y2: y2)
    canExpand[i] = true
  markAxisTouches(true)
  markAxisTouches(false)
  var expandCount = 0
  for i in 0..<rectCount:
    if canExpand[i]:
      expandCount += 1
  writeInt(expandCount)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
