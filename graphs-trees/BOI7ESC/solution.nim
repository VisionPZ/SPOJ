{.push checks: off.}
{.passC: "-O3".}

const digitBase = 48
const viewRadius = 100
const pairReachSquared = int64(4 * viewRadius * viewRadius)
const wallReachSquared = int64(viewRadius * viewRadius)
const infiniteCapacity = 1 shl 20

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - digitBase)
    inc scanPos
  value

let canyonLength = nextInt()
let canyonWidth = nextInt()
let soldierCount = nextInt()
var soldierX = newSeq[int](soldierCount)
var soldierY = newSeq[int](soldierCount)
for index in 0..<soldierCount:
  soldierX[index] = nextInt()
  soldierY[index] = nextInt()

let sourceNode = 2 * soldierCount
let sinkNode = 2 * soldierCount + 1
let nodeTotal = 2 * soldierCount + 2

var graph = newSeq[seq[int]](nodeTotal)
var edgeTarget: seq[int] = @[]
var edgeCapacity: seq[int] = @[]

proc addEdge(fromNode, toNode, capacity: int) =
  graph[fromNode].add edgeTarget.len
  edgeTarget.add toNode
  edgeCapacity.add capacity
  graph[toNode].add edgeTarget.len
  edgeTarget.add fromNode
  edgeCapacity.add 0

proc withinReach(firstX, firstY, secondX, secondY: int): bool =
  let deltaX = int64(firstX) - int64(secondX)
  let deltaY = int64(firstY) - int64(secondY)
  return deltaX * deltaX + deltaY * deltaY <= pairReachSquared

for index in 0..<soldierCount:
  addEdge(2 * index, 2 * index + 1, 1)
  let distanceToBottom = int64(soldierY[index])
  if distanceToBottom * distanceToBottom <= wallReachSquared:
    addEdge(sourceNode, 2 * index, infiniteCapacity)
  let distanceToTop = int64(canyonWidth - soldierY[index])
  if distanceToTop * distanceToTop <= wallReachSquared:
    addEdge(2 * index + 1, sinkNode, infiniteCapacity)

for first in 0..<soldierCount:
  for second in first + 1..<soldierCount:
    if withinReach(soldierX[first], soldierY[first], soldierX[second], soldierY[second]):
      addEdge(2 * first + 1, 2 * second, infiniteCapacity)
      addEdge(2 * second + 1, 2 * first, infiniteCapacity)

var level = newSeq[int](nodeTotal)
var queue = newSeq[int](nodeTotal)
var nextEdge = newSeq[int](nodeTotal)

proc buildLevels(): bool =
  for index in 0..<nodeTotal:
    level[index] = -1
  level[sourceNode] = 0
  var head = 0
  var tail = 0
  queue[tail] = sourceNode
  inc tail
  while head < tail:
    let current = queue[head]
    inc head
    for edgeId in graph[current]:
      let target = edgeTarget[edgeId]
      if edgeCapacity[edgeId] > 0 and level[target] < 0:
        level[target] = level[current] + 1
        queue[tail] = target
        inc tail
  return level[sinkNode] >= 0

proc sendFlow(current, available: int): int =
  if current == sinkNode:
    return available
  while nextEdge[current] < graph[current].len:
    let edgeId = graph[current][nextEdge[current]]
    let target = edgeTarget[edgeId]
    if edgeCapacity[edgeId] > 0 and level[target] == level[current] + 1:
      let pushed = sendFlow(target, min(available, edgeCapacity[edgeId]))
      if pushed > 0:
        edgeCapacity[edgeId] -= pushed
        edgeCapacity[edgeId xor 1] += pushed
        return pushed
    inc nextEdge[current]
  return 0

var totalFlow = 0
while buildLevels():
  for index in 0..<nodeTotal:
    nextEdge[index] = 0
  while true:
    let pushed = sendFlow(sourceNode, infiniteCapacity)
    if pushed == 0:
      break
    totalFlow += pushed

stdout.write $totalFlow
stdout.write '\n'
