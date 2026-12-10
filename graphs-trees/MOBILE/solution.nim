{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infiniteWeight = 1 shl 30

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc flushBuffer() =
  stdout.write outputBuffer
  outputBuffer.setLen 0

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer()

var distances: seq[int] = @[]
var inTree: seq[bool] = @[]
var bestWeight: seq[int] = @[]
var treeParent: seq[int] = @[]
var edgeHead: seq[int] = @[]
var edgeNext: seq[int] = @[]
var edgeTarget: seq[int] = @[]
var edgeWeight: seq[int] = @[]
var stackNode: seq[int] = @[]
var stackPrevious: seq[int] = @[]
var stackMaximum: seq[int] = @[]

while true:
  let matrixSize = nextInt(inputData, scanPos)
  if matrixSize == 0:
    break
  let cellCount = matrixSize * matrixSize
  if distances.len < cellCount:
    distances.setLen(cellCount)
  for cellIndex in 0 .. cellCount - 1:
    distances[cellIndex] = nextInt(inputData, scanPos)
  var isUltrametric = true
  for rowIndex in 0 .. matrixSize - 1:
    let rowOffset = rowIndex * matrixSize
    if distances[rowOffset + rowIndex] != 0:
      isUltrametric = false
    for colIndex in rowIndex + 1 .. matrixSize - 1:
      if distances[rowOffset + colIndex] != distances[colIndex * matrixSize + rowIndex]:
        isUltrametric = false
  for rowIndex in 0 .. matrixSize - 1:
    let rowOffset = rowIndex * matrixSize
    for colIndex in rowIndex + 1 .. matrixSize - 1:
      distances[colIndex * matrixSize + rowIndex] = distances[rowOffset + colIndex]
  if inTree.len < matrixSize:
    inTree.setLen(matrixSize)
    bestWeight.setLen(matrixSize)
    treeParent.setLen(matrixSize)
    edgeHead.setLen(matrixSize)
    stackNode.setLen(matrixSize)
    stackPrevious.setLen(matrixSize)
    stackMaximum.setLen(matrixSize)
  for vertex in 0 .. matrixSize - 1:
    inTree[vertex] = false
    bestWeight[vertex] = infiniteWeight
  bestWeight[0] = 0
  treeParent[0] = -1
  for step in 0 .. matrixSize - 1:
    var picked = -1
    var pickedWeight = infiniteWeight
    for vertex in 0 .. matrixSize - 1:
      if not inTree[vertex] and bestWeight[vertex] < pickedWeight:
        pickedWeight = bestWeight[vertex]
        picked = vertex
    inTree[picked] = true
    let pickedRow = picked * matrixSize
    for vertex in 0 .. matrixSize - 1:
      if not inTree[vertex]:
        let weight = distances[pickedRow + vertex]
        if weight < bestWeight[vertex]:
          bestWeight[vertex] = weight
          treeParent[vertex] = picked
  let edgeCount = 2 * (matrixSize - 1)
  if edgeNext.len < edgeCount:
    edgeNext.setLen(edgeCount)
    edgeTarget.setLen(edgeCount)
    edgeWeight.setLen(edgeCount)
  for vertex in 0 .. matrixSize - 1:
    edgeHead[vertex] = -1
  var freeEdge = 0
  for vertex in 1 .. matrixSize - 1:
    let parent = treeParent[vertex]
    let weight = distances[parent * matrixSize + vertex]
    edgeTarget[freeEdge] = vertex
    edgeWeight[freeEdge] = weight
    edgeNext[freeEdge] = edgeHead[parent]
    edgeHead[parent] = freeEdge
    freeEdge += 1
    edgeTarget[freeEdge] = parent
    edgeWeight[freeEdge] = weight
    edgeNext[freeEdge] = edgeHead[vertex]
    edgeHead[vertex] = freeEdge
    freeEdge += 1
  for source in 0 .. matrixSize - 1:
    if not isUltrametric:
      break
    let sourceRow = source * matrixSize
    var stackSize = 1
    stackNode[0] = source
    stackPrevious[0] = -1
    stackMaximum[0] = 0
    while stackSize > 0:
      stackSize -= 1
      let vertex = stackNode[stackSize]
      let previous = stackPrevious[stackSize]
      let pathMaximum = stackMaximum[stackSize]
      if vertex != source and distances[sourceRow + vertex] != pathMaximum:
        isUltrametric = false
        break
      var edge = edgeHead[vertex]
      while edge >= 0:
        let target = edgeTarget[edge]
        if target != previous:
          let weight = edgeWeight[edge]
          var nextMaximum = pathMaximum
          if weight > nextMaximum:
            nextMaximum = weight
          stackNode[stackSize] = target
          stackPrevious[stackSize] = vertex
          stackMaximum[stackSize] = nextMaximum
          stackSize += 1
        edge = edgeNext[edge]
  if isUltrametric:
    appendOutput("true\n")
  else:
    appendOutput("false\n")
flushBuffer()
