{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48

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
for caseIndex in 0 .. caseCount - 1:
  let dollCount = nextInt(inputData, scanPos)
  var sortedHeights = newSeq[int](dollCount)
  for dollIndex in 0 .. dollCount - 1:
    sortedHeights[dollIndex] = nextInt(inputData, scanPos)
  var containersBefore = newSeq[int](dollCount)
  for dollIndex in 0 .. dollCount - 1:
    containersBefore[dollIndex] = nextInt(inputData, scanPos)
  for sortIndex in 1 .. dollCount - 1:
    let currentHeight = sortedHeights[sortIndex]
    var previousIndex = sortIndex - 1
    while previousIndex >= 0:
      if sortedHeights[previousIndex] <= currentHeight:
        break
      sortedHeights[previousIndex + 1] = sortedHeights[previousIndex]
      previousIndex -= 1
    sortedHeights[previousIndex + 1] = currentHeight
  var groupValues = newSeq[int](dollCount)
  var groupSizes = newSeq[int](dollCount)
  var groupCount = 0
  for heightIndex in 0 .. dollCount - 1:
    if heightIndex == 0 or sortedHeights[heightIndex] != sortedHeights[heightIndex - 1]:
      groupValues[groupCount] = sortedHeights[heightIndex]
      groupSizes[groupCount] = 1
      groupCount += 1
    else:
      groupSizes[groupCount - 1] += 1
  var aliveTree = newSeq[int](groupCount + 1)
  for groupIndex in 0 .. groupCount - 1:
    aliveTree[groupIndex + 1] = groupSizes[groupIndex]
  for treeIndex in 1 .. groupCount:
    let parentIndex = treeIndex + (treeIndex and (-treeIndex))
    if parentIndex <= groupCount:
      aliveTree[parentIndex] += aliveTree[treeIndex]
  var arrangement = newSeq[int](dollCount)
  var remainingCount = dollCount
  var position = dollCount - 1
  while position >= 0:
    var rank = containersBefore[position] + 1
    if rank > remainingCount:
      rank = remainingCount
    if rank < 1:
      rank = 1
    let fromSmallest = remainingCount - rank + 1
    var bestStep = 1
    while bestStep * 2 <= groupCount:
      bestStep = bestStep * 2
    var foundIndex = 0
    var prefixCount = 0
    var step = bestStep
    while step > 0:
      let nextIndex = foundIndex + step
      if nextIndex <= groupCount and prefixCount + aliveTree[nextIndex] < fromSmallest:
        foundIndex = nextIndex
        prefixCount += aliveTree[nextIndex]
      step = step shr 1
    arrangement[position] = groupValues[foundIndex]
    var updateIndex = foundIndex + 1
    while updateIndex <= groupCount:
      aliveTree[updateIndex] -= 1
      updateIndex += (updateIndex and (-updateIndex))
    remainingCount -= 1
    position -= 1
  for dollIndex in 0 .. dollCount - 1:
    if dollIndex > 0:
      appendOutput(" ")
    appendOutput($arrangement[dollIndex])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
