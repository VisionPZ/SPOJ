{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}
{.passC: "-funroll-loops".}

import tables

const firstDigitValue = 48
const infinityDistance = int64(1) shl 60
const flushBlockBytes = 1 shl 18
const denseVertexLimit = 1200

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSeparators() =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(): int =
  skipSeparators()
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

proc nextName(): string =
  skipSeparators()
  result = ""
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    result.add inputData[scanPos]
    inc scanPos

var componentParent: seq[int] = @[]

proc findRoot(vertex: int): int =
  var root = vertex
  while componentParent[root] != root:
    root = componentParent[root]
  var current = vertex
  while componentParent[current] != root:
    let nextVertex = componentParent[current]
    componentParent[current] = root
    current = nextVertex
  root

proc joinComponents(firstVertex: int, secondVertex: int) =
  let firstRoot = findRoot(firstVertex)
  let secondRoot = findRoot(secondVertex)
  if firstRoot != secondRoot:
    componentParent[firstRoot] = secondRoot

var heapKey: seq[int64] = @[]

proc heapPush(key: int64) =
  heapKey.add key
  var position = heapKey.len - 1
  while position > 0:
    let parentPosition = (position - 1) shr 1
    if heapKey[parentPosition] <= heapKey[position]:
      break
    swap(heapKey[parentPosition], heapKey[position])
    position = parentPosition

proc heapPop(): int64 =
  result = heapKey[0]
  let lastPosition = heapKey.len - 1
  heapKey[0] = heapKey[lastPosition]
  heapKey.setLen(lastPosition)
  var position = 0
  while true:
    let leftChild = 2 * position + 1
    if leftChild >= heapKey.len:
      break
    var smallestChild = leftChild
    let rightChild = leftChild + 1
    if rightChild < heapKey.len and heapKey[rightChild] < heapKey[leftChild]:
      smallestChild = rightChild
    if heapKey[position] <= heapKey[smallestChild]:
      break
    swap(heapKey[position], heapKey[smallestChild])
    position = smallestChild

proc denseDiameter(vertexCount: int, edgeFrom: seq[int], edgeTo: seq[int],
                   edgeCost: seq[int64]): int64 =
  let cellCount = vertexCount * vertexCount
  var distance = newSeq[int64](cellCount)
  for cell in 0..<cellCount:
    distance[cell] = infinityDistance
  for vertex in 0..<vertexCount:
    distance[vertex * vertexCount + vertex] = 0
  for edge in 0..<edgeFrom.len:
    let fromVertex = edgeFrom[edge]
    let toVertex = edgeTo[edge]
    let cost = edgeCost[edge]
    let forwardCell = fromVertex * vertexCount + toVertex
    if cost < distance[forwardCell]:
      distance[forwardCell] = cost
      distance[toVertex * vertexCount + fromVertex] = cost
  for middle in 0..<vertexCount:
    let middleRow = middle * vertexCount
    for source in 0..<vertexCount:
      let sourceRow = source * vertexCount
      let distanceThroughMiddle = distance[sourceRow + middle]
      if distanceThroughMiddle < infinityDistance:
        for target in 0..<vertexCount:
          let candidate = distanceThroughMiddle + distance[middleRow + target]
          if candidate < distance[sourceRow + target]:
            distance[sourceRow + target] = candidate
  result = 0
  for cell in 0..<cellCount:
    if distance[cell] > result:
      result = distance[cell]

proc sparseDiameter(vertexCount: int, edgeFrom: seq[int], edgeTo: seq[int],
                    edgeCost: seq[int64]): int64 =
  var adjacencyStart = newSeq[int](vertexCount + 1)
  for edge in 0..<edgeFrom.len:
    inc adjacencyStart[edgeFrom[edge] + 1]
    inc adjacencyStart[edgeTo[edge] + 1]
  for vertex in 0..<vertexCount:
    adjacencyStart[vertex + 1] += adjacencyStart[vertex]
  var cursor = newSeq[int](vertexCount)
  for vertex in 0..<vertexCount:
    cursor[vertex] = adjacencyStart[vertex]
  let slotCount = adjacencyStart[vertexCount]
  var adjacencyTarget = newSeq[int](slotCount)
  var adjacencyCost = newSeq[int64](slotCount)
  for edge in 0..<edgeFrom.len:
    let fromVertex = edgeFrom[edge]
    let toVertex = edgeTo[edge]
    let cost = edgeCost[edge]
    var slot = cursor[fromVertex]
    adjacencyTarget[slot] = toVertex
    adjacencyCost[slot] = cost
    cursor[fromVertex] = slot + 1
    slot = cursor[toVertex]
    adjacencyTarget[slot] = fromVertex
    adjacencyCost[slot] = cost
    cursor[toVertex] = slot + 1
  var distance = newSeq[int64](vertexCount)
  var visitStamp = newSeq[int](vertexCount)
  var stamp = 0
  result = 0
  let vertexKey = int64(vertexCount)
  for source in 0..<vertexCount:
    inc stamp
    distance[source] = 0
    visitStamp[source] = stamp
    heapKey.setLen(0)
    heapPush(int64(source))
    while heapKey.len > 0:
      let key = heapPop()
      let topVertex = int(key mod vertexKey)
      let topDistance = key div vertexKey
      if topDistance > distance[topVertex]:
        continue
      if topDistance > result:
        result = topDistance
      for slot in adjacencyStart[topVertex]..<adjacencyStart[topVertex + 1]:
        let neighbor = adjacencyTarget[slot]
        let candidate = topDistance + adjacencyCost[slot]
        if visitStamp[neighbor] != stamp or candidate < distance[neighbor]:
          visitStamp[neighbor] = stamp
          distance[neighbor] = candidate
          heapPush(candidate * vertexKey + int64(neighbor))

proc preferDense(vertexCount: int, edgeCount: int): bool =
  if vertexCount > denseVertexLimit:
    return false
  var logVertex = 1
  while (1 shl logVertex) < vertexCount:
    inc logVertex
  let denseWork = int64(vertexCount) * int64(vertexCount) * int64(vertexCount)
  let sparseWork = int64(vertexCount) * int64(edgeCount + 1) * int64(logVertex)
  denseWork <= sparseWork

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

let caseCount = nextInt()
for caseIndex in 1..caseCount:
  let edgeCount = nextInt()
  var nameIds = initTable[string, int]()
  componentParent.setLen(0)
  var edgeFrom = newSeq[int](edgeCount)
  var edgeTo = newSeq[int](edgeCount)
  var edgeCost = newSeq[int64](edgeCount)
  for edge in 0..<edgeCount:
    let firstName = nextName()
    let secondName = nextName()
    let cost = int64(nextInt())
    var firstId: int
    if nameIds.hasKey(firstName):
      firstId = nameIds[firstName]
    else:
      firstId = componentParent.len
      nameIds[firstName] = firstId
      componentParent.add firstId
    var secondId: int
    if nameIds.hasKey(secondName):
      secondId = nameIds[secondName]
    else:
      secondId = componentParent.len
      nameIds[secondName] = secondId
      componentParent.add secondId
    joinComponents(firstId, secondId)
    edgeFrom[edge] = firstId
    edgeTo[edge] = secondId
    edgeCost[edge] = cost
  let vertexCount = componentParent.len
  var componentCount = 0
  for vertex in 0..<vertexCount:
    if findRoot(vertex) == vertex:
      inc componentCount
  appendOutput("Case #")
  appendOutput($caseIndex)
  appendOutput(": ")
  if componentCount > 1:
    appendOutput("INFINITE")
  else:
    var diameter: int64
    if preferDense(vertexCount, edgeCount):
      diameter = denseDiameter(vertexCount, edgeFrom, edgeTo, edgeCost)
    else:
      diameter = sparseDiameter(vertexCount, edgeFrom, edgeTo, edgeCost)
    appendOutput($diameter)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen(0)
