{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const lightingModulus = 10007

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  var firstEdge = repeat(-1, nodeCount + 1)
  var edgeTarget = newSeq[int](2 * (nodeCount - 1))
  var edgeNext = newSeq[int](2 * (nodeCount - 1))
  var edgeCount = 0
  for edgeIndex in 0 ..< (nodeCount - 1):
    let streetFrom = nextInt(inputData, scanPos)
    let streetTo = nextInt(inputData, scanPos)
    edgeTarget[edgeCount] = streetTo
    edgeNext[edgeCount] = firstEdge[streetFrom]
    firstEdge[streetFrom] = edgeCount
    edgeCount += 1
    edgeTarget[edgeCount] = streetFrom
    edgeNext[edgeCount] = firstEdge[streetTo]
    firstEdge[streetTo] = edgeCount
    edgeCount += 1

  var parentNode = repeat(0, nodeCount + 1)
  var traversalOrder = newSeq[int](nodeCount)
  var nodeStack = newSeq[int](nodeCount)
  var stackTop = 0
  nodeStack[stackTop] = 1
  stackTop += 1
  parentNode[1] = -1
  var orderCount = 0
  while stackTop > 0:
    stackTop -= 1
    let currentNode = nodeStack[stackTop]
    traversalOrder[orderCount] = currentNode
    orderCount += 1
    var edgeIndex = firstEdge[currentNode]
    while edgeIndex != -1:
      let neighborNode = edgeTarget[edgeIndex]
      if neighborNode != parentNode[currentNode]:
        parentNode[neighborNode] = currentNode
        nodeStack[stackTop] = neighborNode
        stackTop += 1
      edgeIndex = edgeNext[edgeIndex]

  var sizeWhenAbsent = repeat(0, nodeCount + 1)
  var sizeWhenPresent = repeat(0, nodeCount + 1)
  var waysWhenAbsent = repeat(1, nodeCount + 1)
  var waysWhenPresent = repeat(1, nodeCount + 1)
  for stepIndex in 0 ..< orderCount:
    let currentNode = traversalOrder[orderCount - 1 - stepIndex]
    var absentSize = 0
    var absentWays = 1
    var presentSize = 1
    var presentWays = 1
    var edgeIndex = firstEdge[currentNode]
    while edgeIndex != -1:
      let childNode = edgeTarget[edgeIndex]
      if childNode != parentNode[currentNode]:
        absentSize += sizeWhenPresent[childNode]
        absentWays = (absentWays * waysWhenPresent[childNode]) mod lightingModulus
        if sizeWhenAbsent[childNode] < sizeWhenPresent[childNode]:
          presentSize += sizeWhenAbsent[childNode]
          presentWays = (presentWays * waysWhenAbsent[childNode]) mod lightingModulus
        elif sizeWhenAbsent[childNode] > sizeWhenPresent[childNode]:
          presentSize += sizeWhenPresent[childNode]
          presentWays = (presentWays * waysWhenPresent[childNode]) mod lightingModulus
        else:
          presentSize += sizeWhenAbsent[childNode]
          let tiedWays = (waysWhenAbsent[childNode] + waysWhenPresent[childNode]) mod lightingModulus
          presentWays = (presentWays * tiedWays) mod lightingModulus
      edgeIndex = edgeNext[edgeIndex]
    sizeWhenAbsent[currentNode] = absentSize
    sizeWhenPresent[currentNode] = presentSize
    waysWhenAbsent[currentNode] = absentWays
    waysWhenPresent[currentNode] = presentWays

  var bestSize = sizeWhenAbsent[1]
  var bestWays = waysWhenAbsent[1]
  if sizeWhenPresent[1] < bestSize:
    bestSize = sizeWhenPresent[1]
    bestWays = waysWhenPresent[1]
  elif sizeWhenPresent[1] == bestSize:
    bestWays = (bestWays + waysWhenPresent[1]) mod lightingModulus
  appendOutput($bestSize)
  outputBuffer.add ' '
  appendOutput($bestWays)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
