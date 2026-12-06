{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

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

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nodeCount - 1
  var weight = newSeq[int](nodeCount)
  var head = newSeq[int](nodeCount)
  for nodeIndex in 0 .. nodeCount - 1:
    head[nodeIndex] = -1
  var edgeTo = newSeq[int](2 * edgeCount)
  var edgeNext = newSeq[int](2 * edgeCount)
  var edgeDown = newSeq[int](2 * edgeCount)
  var edgeCursor = 0
  for edgeIndex in 0 .. edgeCount - 1:
    let fromNode = nextInt(inputData, scanPos)
    let toNode = nextInt(inputData, scanPos)
    weight[fromNode] -= 1
    weight[toNode] += 1
    edgeTo[edgeCursor] = toNode
    edgeDown[edgeCursor] = 1
    edgeNext[edgeCursor] = head[fromNode]
    head[fromNode] = edgeCursor
    edgeCursor += 1
    edgeTo[edgeCursor] = fromNode
    edgeDown[edgeCursor] = 0
    edgeNext[edgeCursor] = head[toNode]
    head[toNode] = edgeCursor
    edgeCursor += 1
  var parent = newSeq[int](nodeCount)
  var parentDown = newSeq[int](nodeCount)
  var order = newSeq[int](nodeCount)
  for nodeIndex in 0 .. nodeCount - 1:
    parent[nodeIndex] = -1
  parent[0] = 0
  order[0] = 0
  var orderCount = 1
  var scanIndex = 0
  while scanIndex < orderCount:
    let node = order[scanIndex]
    scanIndex += 1
    var edgeIndex = head[node]
    while edgeIndex >= 0:
      let other = edgeTo[edgeIndex]
      if parent[other] < 0:
        parent[other] = node
        parentDown[other] = edgeDown[edgeIndex]
        order[orderCount] = other
        orderCount += 1
      edgeIndex = edgeNext[edgeIndex]
  var dpExcluded = newSeq[int](nodeCount)
  var dpIncluded = newSeq[int](nodeCount)
  for position in countdown(orderCount - 1, 0):
    let node = order[position]
    var excluded = 0
    var included = weight[node]
    var edgeIndex = head[node]
    while edgeIndex >= 0:
      let other = edgeTo[edgeIndex]
      if parent[other] == node:
        if edgeDown[edgeIndex] == 1:
          excluded += max(dpExcluded[other], dpIncluded[other])
          included += dpIncluded[other]
        else:
          excluded += dpExcluded[other]
          included += max(dpExcluded[other], dpIncluded[other])
      edgeIndex = edgeNext[edgeIndex]
    dpExcluded[node] = excluded
    dpIncluded[node] = included
  let answer = max(dpExcluded[0], dpIncluded[0])
  appendOutput("Case " & $caseIndex & ": " & $answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
