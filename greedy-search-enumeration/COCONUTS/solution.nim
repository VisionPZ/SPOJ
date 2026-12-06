{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxNodes = 305
const maxArcs = 91000

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt(data: string, pos: var int): int32 {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int32 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int32(ord(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var headArc: array[0 .. maxNodes, int32]
var targetNode: array[0 .. maxArcs, int32]
var nextArc: array[0 .. maxArcs, int32]
var arcCapacity: array[0 .. maxArcs, int32]
var nodeLevel: array[0 .. maxNodes, int32]
var currentArc: array[0 .. maxNodes, int32]
var queueNodes: array[0 .. maxNodes, int32]
var arcCount: int32 = 0
var nodeCount: int32 = 0
var sourceNode: int32 = 0
var sinkNode: int32 = 0

proc addEdge(startNode, endNode, forwardCap, reverseCap: int32) {.inline.} =
  let fwd = arcCount
  targetNode[fwd] = endNode
  arcCapacity[fwd] = forwardCap
  nextArc[fwd] = headArc[startNode]
  headArc[startNode] = fwd
  let rev = fwd + 1
  targetNode[rev] = startNode
  arcCapacity[rev] = reverseCap
  nextArc[rev] = headArc[endNode]
  headArc[endNode] = rev
  arcCount = rev + 1

proc buildLevels(): bool =
  for i in 0 ..< nodeCount:
    nodeLevel[i] = -1
  nodeLevel[sourceNode] = 0
  queueNodes[0] = sourceNode
  var frontIdx: int32 = 0
  var backIdx: int32 = 1
  while frontIdx < backIdx:
    let node = queueNodes[frontIdx]
    frontIdx += 1
    let nextLvl = nodeLevel[node] + 1
    if nodeLevel[sinkNode] != -1 and nextLvl > nodeLevel[sinkNode]:
      break
    var arc = headArc[node]
    while arc != -1:
      let reached = targetNode[arc]
      if arcCapacity[arc] > 0 and nodeLevel[reached] == -1:
        nodeLevel[reached] = nextLvl
        queueNodes[backIdx] = reached
        backIdx += 1
      arc = nextArc[arc]
  return nodeLevel[sinkNode] != -1

proc sendFlow(node, flowLimit: int32): int32 =
  if node == sinkNode:
    return flowLimit
  var totalPushed: int32 = 0
  var remaining = flowLimit
  var arc = currentArc[node]
  while arc != -1:
    currentArc[node] = arc
    let reached = targetNode[arc]
    if arcCapacity[arc] > 0 and nodeLevel[reached] == nodeLevel[node] + 1:
      let cap = arcCapacity[arc]
      let pushed = sendFlow(reached, if remaining < cap: remaining else: cap)
      if pushed > 0:
        arcCapacity[arc] -= pushed
        arcCapacity[arc xor 1] += pushed
        totalPushed += pushed
        remaining -= pushed
        if remaining == 0:
          return totalPushed
    arc = nextArc[arc]
  currentArc[node] = -1
  if totalPushed == 0:
    nodeLevel[node] = -1
  return totalPushed

proc minimumCost(): int32 =
  var totalFlow: int32 = 0
  while buildLevels():
    for i in 0 ..< nodeCount:
      currentArc[i] = headArc[i]
    while true:
      let pushed = sendFlow(sourceNode, 1000000'i32)
      if pushed == 0:
        break
      totalFlow += pushed
  return totalFlow

while scanPos < inputData.len:
  let guardCount = nextInt(inputData, scanPos)
  let friendCount = nextInt(inputData, scanPos)
  if guardCount == 0 and friendCount == 0:
    break
  nodeCount = guardCount + 2
  sourceNode = 0
  sinkNode = guardCount + 1
  arcCount = 0
  for i in 0 ..< nodeCount:
    headArc[i] = -1
  for i in 1 .. guardCount:
    let belief = nextInt(inputData, scanPos)
    if belief == 1:
      addEdge(sourceNode, i, 1, 0)
    else:
      addEdge(i, sinkNode, 1, 0)
  for i in 0 ..< friendCount:
    let u = nextInt(inputData, scanPos)
    let v = nextInt(inputData, scanPos)
    addEdge(u, v, 1, 1)
  appendOutput($minimumCost())
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
