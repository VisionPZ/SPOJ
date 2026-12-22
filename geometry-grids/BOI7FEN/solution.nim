{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

const outerMargin = 1
const coordinateCeiling = 10000
const infiniteCapacity = 1000000000

proc compareInts(first, second: int): int =
  if first < second: -1
  elif first > second: 1
  else: 0

proc sortUnique(values: var seq[int]) =
  sort(values, compareInts)
  var writeIndex = 1
  for readIndex in 1..<values.len:
    if values[readIndex] != values[writeIndex - 1]:
      values[writeIndex] = values[readIndex]
      inc writeIndex
  values.setLen(writeIndex)

let buildingCount = nextInt()
var topX = newSeq[int](buildingCount)
var topY = newSeq[int](buildingCount)
var bottomX = newSeq[int](buildingCount)
var bottomY = newSeq[int](buildingCount)
var xCoordinates = newSeq[int](2 * buildingCount + 2)
var yCoordinates = newSeq[int](2 * buildingCount + 2)
xCoordinates[0] = -outerMargin
xCoordinates[1] = coordinateCeiling + outerMargin
yCoordinates[0] = -outerMargin
yCoordinates[1] = coordinateCeiling + outerMargin
for building in 0..<buildingCount:
  topX[building] = nextInt()
  topY[building] = nextInt()
  bottomX[building] = nextInt()
  bottomY[building] = nextInt()
  xCoordinates[2 + 2 * building] = topX[building]
  xCoordinates[3 + 2 * building] = bottomX[building]
  yCoordinates[2 + 2 * building] = topY[building]
  yCoordinates[3 + 2 * building] = bottomY[building]
sortUnique(xCoordinates)
sortUnique(yCoordinates)

let columnCount = xCoordinates.len - 1
let rowCount = yCoordinates.len - 1
let cellCount = columnCount * rowCount

var coordinateIndex = newSeq[int](coordinateCeiling + 2 * outerMargin + 1)
for index in 0..<coordinateIndex.len:
  coordinateIndex[index] = -1
for index in 0..<xCoordinates.len:
  coordinateIndex[xCoordinates[index] + outerMargin] = index

proc columnOf(coordinate: int): int =
  coordinateIndex[coordinate + outerMargin]

var rowIndex = newSeq[int](coordinateCeiling + 2 * outerMargin + 1)
for index in 0..<rowIndex.len:
  rowIndex[index] = -1
for index in 0..<yCoordinates.len:
  rowIndex[yCoordinates[index] + outerMargin] = index

proc rowOf(coordinate: int): int =
  rowIndex[coordinate + outerMargin]

var parent = newSeq[int](cellCount)
for cell in 0..<cellCount:
  parent[cell] = cell

proc findRoot(cell: int): int =
  var current = cell
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current

proc unite(first, second: int) =
  let firstRoot = findRoot(first)
  let secondRoot = findRoot(second)
  if firstRoot != secondRoot:
    parent[secondRoot] = firstRoot

var mansionCell = 0
for building in 0..<buildingCount:
  let leftColumn = columnOf(topX[building])
  let rightColumn = columnOf(bottomX[building])
  let topRow = rowOf(topY[building])
  let bottomRow = rowOf(bottomY[building])
  let baseCell = topRow * columnCount + leftColumn
  if building == 0:
    mansionCell = baseCell
  for column in leftColumn..<rightColumn:
    for row in topRow..<bottomRow:
      unite(baseCell, row * columnCount + column)

var componentOfCell = newSeq[int](cellCount)
var componentId = newSeq[int](cellCount)
for cell in 0..<cellCount:
  componentId[cell] = -1
var componentCount = 0
for cell in 0..<cellCount:
  let root = findRoot(cell)
  if componentId[root] < 0:
    componentId[root] = componentCount
    inc componentCount
  componentOfCell[cell] = componentId[root]

let sourceNode = componentCount
let sinkNode = componentCount + 1
let nodeCount = componentCount + 2
var head = newSeq[int](nodeCount)
for node in 0..<nodeCount:
  head[node] = -1
var arcTarget: seq[int] = @[]
var arcNext: seq[int] = @[]
var arcCapacity: seq[int] = @[]

proc addArcPair(fromNode, toNode, forwardCapacity, backwardCapacity: int) =
  arcTarget.add toNode
  arcCapacity.add forwardCapacity
  arcNext.add head[fromNode]
  head[fromNode] = arcTarget.len - 1
  arcTarget.add fromNode
  arcCapacity.add backwardCapacity
  arcNext.add head[toNode]
  head[toNode] = arcTarget.len - 1

addArcPair(sourceNode, componentOfCell[mansionCell], infiniteCapacity, 0)
for row in 0..<rowCount:
  for column in 0..<columnCount:
    let cell = row * columnCount + column
    if row == 0 or row == rowCount - 1 or column == 0 or column == columnCount - 1:
      addArcPair(componentOfCell[cell], sinkNode, infiniteCapacity, 0)

for row in 0..<rowCount:
  for column in 0..<columnCount:
    let cell = row * columnCount + column
    let component = componentOfCell[cell]
    if column + 1 < columnCount:
      let neighborComponent = componentOfCell[cell + 1]
      if component != neighborComponent:
        let edgeLength = yCoordinates[row + 1] - yCoordinates[row]
        addArcPair(component, neighborComponent, edgeLength, edgeLength)
    if row + 1 < rowCount:
      let neighborComponent = componentOfCell[cell + columnCount]
      if component != neighborComponent:
        let edgeLength = xCoordinates[column + 1] - xCoordinates[column]
        addArcPair(component, neighborComponent, edgeLength, edgeLength)

var level = newSeq[int](nodeCount)
var currentArc = newSeq[int](nodeCount)
var queue = newSeq[int](nodeCount)

proc buildLevels(): bool =
  for node in 0..<nodeCount:
    level[node] = -1
  level[sourceNode] = 0
  var queueHead = 0
  var queueTail = 0
  queue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let node = queue[queueHead]
    inc queueHead
    var arc = head[node]
    while arc != -1:
      let target = arcTarget[arc]
      if arcCapacity[arc] > 0 and level[target] < 0:
        level[target] = level[node] + 1
        queue[queueTail] = target
        inc queueTail
      arc = arcNext[arc]
  level[sinkNode] >= 0

var pathNodes = newSeq[int](nodeCount)
var pathArcs = newSeq[int](nodeCount)

proc sendBlockingFlow(): int =
  result = 0
  for node in 0..<nodeCount:
    currentArc[node] = head[node]
  var pathLength = 0
  pathNodes[0] = sourceNode
  while pathLength >= 0:
    let node = pathNodes[pathLength]
    if node == sinkNode:
      var bottleneck = high(int)
      for depth in 0..<pathLength:
        if arcCapacity[pathArcs[depth]] < bottleneck:
          bottleneck = arcCapacity[pathArcs[depth]]
      for depth in 0..<pathLength:
        arcCapacity[pathArcs[depth]] -= bottleneck
        arcCapacity[pathArcs[depth] xor 1] += bottleneck
      result += bottleneck
      var retreat = pathLength
      for depth in 0..<pathLength:
        if arcCapacity[pathArcs[depth]] == 0:
          retreat = depth
          break
      pathLength = retreat
    else:
      var arc = currentArc[node]
      while arc != -1:
        let target = arcTarget[arc]
        if arcCapacity[arc] > 0 and level[target] == level[node] + 1:
          break
        arc = arcNext[arc]
      currentArc[node] = arc
      if arc == -1:
        level[node] = -1
        dec pathLength
      else:
        pathArcs[pathLength] = arc
        inc pathLength
        pathNodes[pathLength] = arcTarget[arc]

var answer = 0
while buildLevels():
  answer += sendBlockingFlow()

var outputBuffer = ""
outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
