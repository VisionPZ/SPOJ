{.push checks: off.}
{.passC: "-O3".}

import tables

const flushBlockBytes = 1 shl 17
const hashSeedA = 0x9e3779b97f4a7c15'u64
const hashSeedB = 0xbf58476d1ce4e5b9'u64
const hashSeedC = 0x94d049bb133111eb'u64
const hashSeedD = 0x243f6a8885a308d3'u64
const hashSeedE = 0x13198a2e03707344'u64
const hashSeedF = 0xa4093822299f31d0'u64

type
  TreeHash = array[4, uint64]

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

proc mixFirst(value: uint64): uint64 =
  var mixed = value + hashSeedA
  mixed = (mixed xor (mixed shr 30)) * hashSeedB
  mixed = (mixed xor (mixed shr 27)) * hashSeedC
  return mixed xor (mixed shr 31)

proc mixSecond(value: uint64): uint64 =
  var mixed = value + hashSeedD
  mixed = (mixed xor (mixed shr 30)) * hashSeedE
  mixed = (mixed xor (mixed shr 27)) * hashSeedF
  return mixed xor (mixed shr 31)

proc combineNodeFirst(sumPart: uint64, xorPart: uint64): uint64 =
  return mixFirst(sumPart xor (xorPart * hashSeedB) xor hashSeedD)

proc combineNodeSecond(sumPart: uint64, xorPart: uint64): uint64 =
  return mixSecond(sumPart xor (xorPart * hashSeedE) xor hashSeedA)

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var edgeTarget: seq[int]
var edgeLink: seq[int]
var nodeHead: seq[int]
var edgeCursor = 0

proc resetEdges(nodeTotal: int) =
  edgeTarget = newSeq[int](2 * nodeTotal + 4)
  edgeLink = newSeq[int](2 * nodeTotal + 4)
  nodeHead = newSeq[int](nodeTotal + 1)
  for node in 0 .. nodeTotal:
    nodeHead[node] = -1
  edgeCursor = 0

proc addEdge(sourceNode, targetNode: int) =
  edgeTarget[edgeCursor] = targetNode
  edgeLink[edgeCursor] = nodeHead[sourceNode]
  nodeHead[sourceNode] = edgeCursor
  edgeCursor += 1

proc findCenters(nodeTotal: int): seq[int] =
  var walkParent = newSeq[int](nodeTotal)
  for node in 0 .. nodeTotal - 1:
    walkParent[node] = -1
  var walkOrder = newSeq[int]()
  walkParent[0] = -2
  walkOrder.add 0
  var walkCursor = 0
  while walkCursor < walkOrder.len:
    let node = walkOrder[walkCursor]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == -1:
        walkParent[neighbor] = node
        walkOrder.add neighbor
      edgeIndex = edgeLink[edgeIndex]
    walkCursor += 1
  var subtreeSizes = newSeq[int](nodeTotal)
  for node in 0 .. nodeTotal - 1:
    subtreeSizes[node] = 1
  for orderPos in countdown(walkOrder.len - 1, 0):
    let node = walkOrder[orderPos]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == node:
        subtreeSizes[node] += subtreeSizes[neighbor]
      edgeIndex = edgeLink[edgeIndex]
  var centers = newSeq[int]()
  for node in 0 .. nodeTotal - 1:
    var largestPart = nodeTotal - subtreeSizes[node]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if walkParent[neighbor] == node and subtreeSizes[neighbor] > largestPart:
        largestPart = subtreeSizes[neighbor]
      edgeIndex = edgeLink[edgeIndex]
    if largestPart <= nodeTotal div 2:
      centers.add node
  return centers

proc countLeafShapes(nodeTotal: int): int =
  if nodeTotal <= 2:
    return 1
  let centers = findCenters(nodeTotal)
  let virtualRoot = nodeTotal
  addEdge(virtualRoot, centers[0])
  if centers.len == 2:
    addEdge(virtualRoot, centers[1])
  var rootedParent = newSeq[int](nodeTotal + 1)
  for node in 0 .. nodeTotal:
    rootedParent[node] = -1
  var rootedOrder = newSeq[int]()
  rootedParent[virtualRoot] = -2
  rootedOrder.add virtualRoot
  var orderCursor = 0
  while orderCursor < rootedOrder.len:
    let node = rootedOrder[orderCursor]
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == -1:
        rootedParent[neighbor] = node
        rootedOrder.add neighbor
      edgeIndex = edgeLink[edgeIndex]
    orderCursor += 1
  var subtreeSizes = newSeq[int](nodeTotal + 1)
  var sumFirst = newSeq[uint64](nodeTotal + 1)
  var xorFirst = newSeq[uint64](nodeTotal + 1)
  var hashFirst = newSeq[uint64](nodeTotal + 1)
  var sumSecond = newSeq[uint64](nodeTotal + 1)
  var xorSecond = newSeq[uint64](nodeTotal + 1)
  var hashSecond = newSeq[uint64](nodeTotal + 1)
  for orderPos in countdown(rootedOrder.len - 1, 0):
    let node = rootedOrder[orderPos]
    var sizeAcc = 1
    var s1 = 0'u64
    var x1 = 0'u64
    var s2 = 0'u64
    var x2 = 0'u64
    var edgeIndex = nodeHead[node]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == node:
        sizeAcc += subtreeSizes[neighbor]
        s1 += mixFirst(hashFirst[neighbor])
        x1 = x1 xor mixFirst(hashFirst[neighbor] + hashSeedA)
        s2 += mixSecond(hashSecond[neighbor])
        x2 = x2 xor mixSecond(hashSecond[neighbor] + hashSeedD)
      edgeIndex = edgeLink[edgeIndex]
    subtreeSizes[node] = sizeAcc
    sumFirst[node] = s1
    xorFirst[node] = x1
    hashFirst[node] = combineNodeFirst(s1, x1)
    sumSecond[node] = s2
    xorSecond[node] = x2
    hashSecond[node] = combineNodeSecond(s2, x2)
  var halfChildren: seq[int] = @[]
  if centers.len == 1 and (nodeTotal mod 2 == 1):
    let halfTarget = (nodeTotal - 1) div 2
    var edgeIndex = nodeHead[centers[0]]
    while edgeIndex != -1:
      let neighbor = edgeTarget[edgeIndex]
      if rootedParent[neighbor] == centers[0] and subtreeSizes[neighbor] == halfTarget:
        halfChildren.add neighbor
      edgeIndex = edgeLink[edgeIndex]
  var uniqueShapes = initTable[TreeHash, bool]()
  for leaf in 0 .. nodeTotal - 1:
    if subtreeSizes[leaf] != 1:
      continue
    var current = leaf
    var parentNode = rootedParent[current]
    var curS1 = sumFirst[parentNode] - mixFirst(hashFirst[current])
    var curX1 = xorFirst[parentNode] xor mixFirst(hashFirst[current] + hashSeedA)
    var curH1 = combineNodeFirst(curS1, curX1)
    var curS2 = sumSecond[parentNode] - mixSecond(hashSecond[current])
    var curX2 = xorSecond[parentNode] xor mixSecond(hashSecond[current] + hashSeedD)
    var curH2 = combineNodeSecond(curS2, curX2)
    var topBranch = current
    current = parentNode
    parentNode = rootedParent[current]
    while parentNode != virtualRoot:
      curS1 = sumFirst[parentNode] - mixFirst(hashFirst[current]) + mixFirst(curH1)
      curX1 = xorFirst[parentNode] xor mixFirst(hashFirst[current] + hashSeedA) xor mixFirst(curH1 + hashSeedA)
      curH1 = combineNodeFirst(curS1, curX1)
      curS2 = sumSecond[parentNode] - mixSecond(hashSecond[current]) + mixSecond(curH2)
      curX2 = xorSecond[parentNode] xor mixSecond(hashSecond[current] + hashSeedD) xor mixSecond(curH2 + hashSeedD)
      curH2 = combineNodeSecond(curS2, curX2)
      topBranch = current
      current = parentNode
      parentNode = rootedParent[current]
    var signature: TreeHash
    if centers.len == 2:
      let otherCenter = if current == centers[0]: centers[1] else: centers[0]
      let mergedS1 = sumFirst[otherCenter] + mixFirst(curH1)
      let mergedX1 = xorFirst[otherCenter] xor mixFirst(curH1 + hashSeedA)
      let mergedS2 = sumSecond[otherCenter] + mixSecond(curH2)
      let mergedX2 = xorSecond[otherCenter] xor mixSecond(curH2 + hashSeedD)
      signature = [combineNodeFirst(mergedS1, mergedX1), combineNodeSecond(mergedS2, mergedX2), 0'u64, 0'u64]
    else:
      var secondCenter = -1
      for candidate in halfChildren:
        if candidate != topBranch:
          secondCenter = candidate
          break
      if secondCenter == -1:
        signature = [curH1, curH2, 0'u64, 0'u64]
      else:
        let splitS1 = curS1 - mixFirst(hashFirst[secondCenter])
        let splitX1 = curX1 xor mixFirst(hashFirst[secondCenter] + hashSeedA)
        let leftH1 = combineNodeFirst(splitS1, splitX1)
        let splitS2 = curS2 - mixSecond(hashSecond[secondCenter])
        let splitX2 = curX2 xor mixSecond(hashSecond[secondCenter] + hashSeedD)
        let leftH2 = combineNodeSecond(splitS2, splitX2)
        let rightH1 = hashFirst[secondCenter]
        let rightH2 = hashSecond[secondCenter]
        if leftH1 < rightH1 or (leftH1 == rightH1 and leftH2 <= rightH2):
          signature = [leftH1, leftH2, rightH1, rightH2]
        else:
          signature = [rightH1, rightH2, leftH1, leftH2]
    uniqueShapes[signature] = true
  return uniqueShapes.len

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let nodeCount = nextInt(inputData, scanPos)
  resetEdges(nodeCount)
  for edgeIndex in 0 .. nodeCount - 2:
    let firstNode = nextInt(inputData, scanPos)
    let secondNode = nextInt(inputData, scanPos)
    addEdge(firstNode, secondNode)
    addEdge(secondNode, firstNode)
  let shapeCount = countLeafShapes(nodeCount)
  appendOutput($shapeCount)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
