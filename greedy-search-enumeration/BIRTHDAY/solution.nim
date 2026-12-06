{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

import algorithm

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

var childCount = nextInt(inputData, scanPos)
var targetOrder = newSeq[int](childCount)
for index in 0 .. childCount - 1:
  targetOrder[index] = nextInt(inputData, scanPos)

var childPosition = newSeq[int](childCount)
for index in 0 .. childCount - 1:
  childPosition[targetOrder[index] - 1] = index

var offsets = newSeq[int](childCount)
for childId in 0 .. childCount - 1:
  offsets[childId] = (childPosition[childId] - childId + childCount) mod childCount

sort(offsets)

var doubleOffsets = newSeq[int](childCount * 2)
var prefixSums = newSeq[int64](childCount * 2 + 1)
for index in 0 .. childCount - 1:
  doubleOffsets[index] = offsets[index]
  doubleOffsets[index + childCount] = offsets[index] + childCount
for index in 0 .. childCount * 2 - 1:
  prefixSums[index + 1] = prefixSums[index] + int64(doubleOffsets[index])

var bestTotal = int64 high(int64)
var halfCount = childCount div 2
var rightBoundary = 0

for startIndex in 0 .. childCount - 1:
  var baseValue = doubleOffsets[startIndex]
  if rightBoundary < startIndex:
    rightBoundary = startIndex
  while rightBoundary < startIndex + childCount and
        doubleOffsets[rightBoundary] - baseValue <= halfCount:
    rightBoundary += 1
  var leftCount = rightBoundary - startIndex
  var leftSum = (prefixSums[rightBoundary] - prefixSums[startIndex]) -
                int64(leftCount) * int64(baseValue)
  var rightCount = startIndex + childCount - rightBoundary
  var rightSum = int64(rightCount) * int64(childCount) -
                 (prefixSums[startIndex + childCount] - prefixSums[rightBoundary]) +
                 int64(rightCount) * int64(baseValue)
  var currentTotal = leftSum + rightSum
  if currentTotal < bestTotal:
    bestTotal = currentTotal

appendOutput($bestTotal & "\n")
stdout.write outputBuffer
outputBuffer.setLen 0