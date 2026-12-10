{.push checks: off.}
{.passC: "-O3".}

import math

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

proc hasMore(data: string, pos: int): bool =
  var cursor = pos
  while cursor < data.len:
    if data[cursor] >= '0' and data[cursor] <= '9':
      return true
    cursor += 1
  return false

proc integerSquareRoot(value: int64): int64 =
  if value <= 1:
    return value
  var guess = int64(sqrt(float64(value)))
  while (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess > value:
    guess -= 1
  return guess

proc findNext(parent: var seq[int], index: int): int =
  var root = index
  while parent[root] != root:
    root = parent[root]
  var cursor = index
  while parent[cursor] != root:
    let following = parent[cursor]
    parent[cursor] = root
    cursor = following
  return root

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var caseNumber = 0
while hasMore(inputData, scanPos):
  let valueCount = nextInt(inputData, scanPos)
  var values = newSeq[int64](valueCount)
  for valueIndex in 0 .. valueCount - 1:
    values[valueIndex] = int64(nextInt(inputData, scanPos))
  var fenwickSum = newSeq[int64](valueCount + 1)
  for valueIndex in 1 .. valueCount:
    fenwickSum[valueIndex] += values[valueIndex - 1]
    let parentIndex = valueIndex + (valueIndex and -valueIndex)
    if parentIndex <= valueCount:
      fenwickSum[parentIndex] += fenwickSum[valueIndex]
  var nextUnsettled = newSeq[int](valueCount + 1)
  nextUnsettled[valueCount] = valueCount
  for valueIndex in countdown(valueCount - 1, 0):
    if values[valueIndex] <= 1:
      nextUnsettled[valueIndex] = nextUnsettled[valueIndex + 1]
    else:
      nextUnsettled[valueIndex] = valueIndex
  let operationCount = nextInt(inputData, scanPos)
  caseNumber += 1
  appendOutput("Case #")
  appendOutput($caseNumber)
  appendOutput(":\n")
  for operationIndex in 0 .. operationCount - 1:
    let operationKind = nextInt(inputData, scanPos)
    var leftIndex = nextInt(inputData, scanPos) - 1
    var rightIndex = nextInt(inputData, scanPos) - 1
    if leftIndex > rightIndex:
      let temporary = leftIndex
      leftIndex = rightIndex
      rightIndex = temporary
    if operationKind == 0:
      var position = findNext(nextUnsettled, leftIndex)
      while position <= rightIndex:
        let currentValue = values[position]
        let rootedValue = integerSquareRoot(currentValue)
        values[position] = rootedValue
        var node = position + 1
        while node <= valueCount:
          fenwickSum[node] += rootedValue - currentValue
          node += node and -node
        if rootedValue <= 1:
          nextUnsettled[position] = findNext(nextUnsettled, position + 1)
        position = findNext(nextUnsettled, position + 1)
    else:
      var total: int64 = 0
      var node = rightIndex + 1
      while node > 0:
        total += fenwickSum[node]
        node -= node and -node
      node = leftIndex
      while node > 0:
        total -= fenwickSum[node]
        node -= node and -node
      appendOutput($total)
      outputBuffer.add '\n'
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
