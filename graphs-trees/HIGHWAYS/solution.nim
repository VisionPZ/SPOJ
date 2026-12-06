{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const unreachableDist = 1_000_000_000_000'i64
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

proc heapPush(heapDist: var seq[int64], heapNode: var seq[int], heapLen: var int, dist: int64, node: int) =
  if heapLen >= heapDist.len:
    heapDist.add dist
    heapNode.add node
  else:
    heapDist[heapLen] = dist
    heapNode[heapLen] = node
  var idx = heapLen
  heapLen = heapLen + 1
  while idx > 0:
    let parent = (idx - 1) shr 1
    if heapDist[parent] <= heapDist[idx]:
      break
    swap(heapDist[parent], heapDist[idx])
    swap(heapNode[parent], heapNode[idx])
    idx = parent

proc heapPop(heapDist: var seq[int64], heapNode: var seq[int], heapLen: var int, outDist: var int64, outNode: var int) =
  outDist = heapDist[0]
  outNode = heapNode[0]
  heapLen = heapLen - 1
  if heapLen > 0:
    heapDist[0] = heapDist[heapLen]
    heapNode[0] = heapNode[heapLen]
    var idx = 0
    while true:
      let leftChild = idx * 2 + 1
      if leftChild >= heapLen:
        break
      var bestChild = leftChild
      let rightChild = leftChild + 1
      if rightChild < heapLen and heapDist[rightChild] < heapDist[leftChild]:
        bestChild = rightChild
      if heapDist[idx] <= heapDist[bestChild]:
        break
      swap(heapDist[idx], heapDist[bestChild])
      swap(heapNode[idx], heapNode[bestChild])
      idx = bestChild

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var headEdge: seq[int]
var edgeTo: seq[int]
var edgeWeight: seq[int]
var edgeNext: seq[int]
var dist: seq[int64]
var heapDist: seq[int64]
var heapNode: seq[int]
var outputBuffer = ""

for _ in 1 .. caseCount:
  let cityCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  let startCity = nextInt(inputData, scanPos)
  let endCity = nextInt(inputData, scanPos)
  headEdge.setLen(cityCount + 1)
  dist.setLen(cityCount + 1)
  for city in 1 .. cityCount:
    headEdge[city] = -1
    dist[city] = unreachableDist
  let totalHalfEdges = roadCount * 2
  edgeTo.setLen(totalHalfEdges)
  edgeWeight.setLen(totalHalfEdges)
  edgeNext.setLen(totalHalfEdges)
  var edgeIdx = 0
  for _ in 1 .. roadCount:
    let cityA = nextInt(inputData, scanPos)
    let cityB = nextInt(inputData, scanPos)
    let weight = nextInt(inputData, scanPos)
    edgeTo[edgeIdx] = cityB
    edgeWeight[edgeIdx] = weight
    edgeNext[edgeIdx] = headEdge[cityA]
    headEdge[cityA] = edgeIdx
    edgeIdx = edgeIdx + 1
    edgeTo[edgeIdx] = cityA
    edgeWeight[edgeIdx] = weight
    edgeNext[edgeIdx] = headEdge[cityB]
    headEdge[cityB] = edgeIdx
    edgeIdx = edgeIdx + 1
  var heapLen = 0
  dist[startCity] = 0'i64
  heapPush(heapDist, heapNode, heapLen, 0'i64, startCity)
  while heapLen > 0:
    var curDist = 0'i64
    var curCity = 0
    heapPop(heapDist, heapNode, heapLen, curDist, curCity)
    if curCity == endCity:
      break
    if curDist != dist[curCity]:
      continue
    var cursor = headEdge[curCity]
    while cursor != -1:
      let nextCity = edgeTo[cursor]
      let candDist = curDist + int64(edgeWeight[cursor])
      if candDist < dist[nextCity]:
        dist[nextCity] = candDist
        heapPush(heapDist, heapNode, heapLen, candDist, nextCity)
      cursor = edgeNext[cursor]
  if dist[endCity] >= unreachableDist:
    outputBuffer.add "NONE\n"
  else:
    outputBuffer.add $dist[endCity]
    outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
