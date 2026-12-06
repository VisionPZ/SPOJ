{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxKnights = 1024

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

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var hates: array[maxKnights * maxKnights, bool]
var adjacencyRow: array[maxKnights * maxKnights, int16]
var degree: array[maxKnights, int32]
var discovery: array[maxKnights, int32]
var lowLink: array[maxKnights, int32]
var parentVertex: array[maxKnights, int32]
var colorValue: array[maxKnights, int32]
var componentMark: array[maxKnights, int32]
var inComponent: array[maxKnights, int32]
var canSit: array[maxKnights, bool]
var edgeStack: array[maxKnights * maxKnights, int32]
var edgeStackSize = 0
var componentVertices: array[maxKnights, int32]
var vertexQueue: array[maxKnights, int32]
var discoveryTimer = 0'i32
var componentId = 0'i32
var componentSerial = 0'i32

proc examineComponent(setSize: int) =
  componentId += 1
  for memberIndex in 0 .. setSize - 1:
    componentMark[int(componentVertices[memberIndex])] = componentId
  var queueHead = 0
  var queueTail = 0
  let startVertex = componentVertices[0]
  colorValue[int(startVertex)] = 0
  vertexQueue[queueTail] = startVertex
  queueTail += 1
  var oddCycle = false
  while queueHead < queueTail and not oddCycle:
    let currentVertex = int(vertexQueue[queueHead])
    queueHead += 1
    let rowBase = currentVertex * maxKnights
    for neighborIndex in 0 .. int(degree[currentVertex]) - 1:
      let neighbor = int(adjacencyRow[rowBase + neighborIndex])
      if componentMark[neighbor] != componentId:
        continue
      if colorValue[neighbor] == -1:
        colorValue[neighbor] = 1 - colorValue[currentVertex]
        vertexQueue[queueTail] = int32(neighbor)
        queueTail += 1
      elif colorValue[neighbor] == colorValue[currentVertex]:
        oddCycle = true
        break
  if oddCycle:
    for memberIndex in 0 .. setSize - 1:
      canSit[int(componentVertices[memberIndex])] = true
  for memberIndex in 0 .. setSize - 1:
    colorValue[int(componentVertices[memberIndex])] = -1

proc visitVertex(startVertex: int) =
  discovery[startVertex] = discoveryTimer
  lowLink[startVertex] = discoveryTimer
  discoveryTimer += 1
  let rowBase = startVertex * maxKnights
  for neighborIndex in 0 .. int(degree[startVertex]) - 1:
    let neighbor = int(adjacencyRow[rowBase + neighborIndex])
    if discovery[neighbor] == -1:
      parentVertex[neighbor] = int32(startVertex)
      edgeStack[edgeStackSize] = int32(startVertex)
      edgeStack[edgeStackSize + 1] = int32(neighbor)
      edgeStackSize += 2
      visitVertex(neighbor)
      if lowLink[neighbor] < lowLink[startVertex]:
        lowLink[startVertex] = lowLink[neighbor]
      if lowLink[neighbor] >= discovery[startVertex]:
        var setSize = 0
        componentSerial += 1
        while true:
          edgeStackSize -= 2
          let savedFirst = int(edgeStack[edgeStackSize])
          let savedSecond = int(edgeStack[edgeStackSize + 1])
          if inComponent[savedFirst] != componentSerial:
            inComponent[savedFirst] = componentSerial
            componentVertices[setSize] = int32(savedFirst)
            setSize += 1
          if inComponent[savedSecond] != componentSerial:
            inComponent[savedSecond] = componentSerial
            componentVertices[setSize] = int32(savedSecond)
            setSize += 1
          if savedFirst == startVertex and savedSecond == neighbor:
            break
        examineComponent(setSize)
    elif neighbor != int(parentVertex[startVertex]) and discovery[neighbor] < discovery[startVertex]:
      edgeStack[edgeStackSize] = int32(startVertex)
      edgeStack[edgeStackSize + 1] = int32(neighbor)
      edgeStackSize += 2
      if discovery[neighbor] < lowLink[startVertex]:
        lowLink[startVertex] = discovery[neighbor]

while true:
  let requestedKnights = nextInt(inputData, scanPos)
  let requestedPairs = nextInt(inputData, scanPos)
  if requestedKnights == 0 and requestedPairs == 0:
    break
  for cellIndex in 0 .. requestedKnights * requestedKnights - 1:
    hates[cellIndex] = false
  for pairIndex in 0 .. requestedPairs - 1:
    let firstKnight = nextInt(inputData, scanPos) - 1
    let secondKnight = nextInt(inputData, scanPos) - 1
    hates[firstKnight * requestedKnights + secondKnight] = true
    hates[secondKnight * requestedKnights + firstKnight] = true

  for knightIndex in 0 .. requestedKnights - 1:
    degree[knightIndex] = 0
  for firstKnight in 0 .. requestedKnights - 1:
    for secondKnight in firstKnight + 1 .. requestedKnights - 1:
      if not hates[firstKnight * requestedKnights + secondKnight]:
        adjacencyRow[firstKnight * maxKnights + int(degree[firstKnight])] = int16(secondKnight)
        degree[firstKnight] += 1
        adjacencyRow[secondKnight * maxKnights + int(degree[secondKnight])] = int16(firstKnight)
        degree[secondKnight] += 1

  for knightIndex in 0 .. requestedKnights - 1:
    discovery[knightIndex] = -1
    parentVertex[knightIndex] = -1
    colorValue[knightIndex] = -1
    componentMark[knightIndex] = 0
    canSit[knightIndex] = false
  discoveryTimer = 0
  componentId = 0
  edgeStackSize = 0

  for vertex in 0 .. requestedKnights - 1:
    if discovery[vertex] == -1:
      visitVertex(vertex)
    edgeStackSize = 0

  var expelledCount = 0
  for vertex in 0 .. requestedKnights - 1:
    if not canSit[vertex]:
      expelledCount += 1
  appendOutput($expelledCount)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
