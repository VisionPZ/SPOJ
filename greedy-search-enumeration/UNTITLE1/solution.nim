{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const blockWidth = 512

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return signValue * value

var sequenceLength = 0
var blockCount = 0
var baseValues = newSeq[int64](0)
var blockOffsets = newSeq[int](0)
var blockLazy = newSeq[int64](0)
var blockTotals = newSeq[int64](0)
var blockPrefix = newSeq[int64](0)
var prefixOffsets = newSeq[int](0)
var hullIndex: seq[seq[int]] = @[]

proc prefixAt(blockIndex, offsetValue: int): int64 =
  return blockPrefix[prefixOffsets[blockIndex] + offsetValue]

proc rebuildBlock(blockIndex: int) =
  let startIndex = blockOffsets[blockIndex]
  let stopIndex = blockOffsets[blockIndex + 1]
  let blockLength = stopIndex - startIndex
  var runningTotal: int64 = 0
  blockPrefix[prefixOffsets[blockIndex]] = 0
  for offsetValue in 1 .. blockLength:
    runningTotal = runningTotal + baseValues[startIndex + offsetValue - 1]
    blockPrefix[prefixOffsets[blockIndex] + offsetValue] = runningTotal
  blockTotals[blockIndex] = runningTotal
  var hull = newSeq[int](blockLength)
  var hullSize = 0
  for offsetValue in 1 .. blockLength:
    while hullSize >= 2:
      let firstOffset = hull[hullSize - 2]
      let secondOffset = hull[hullSize - 1]
      let firstSpan = int64(secondOffset - firstOffset)
      let secondSpan = int64(offsetValue - secondOffset)
      let firstRise = prefixAt(blockIndex, secondOffset) - prefixAt(blockIndex, firstOffset)
      let secondRise = prefixAt(blockIndex, offsetValue) - prefixAt(blockIndex, secondOffset)
      if firstSpan * secondRise - firstRise * secondSpan >= 0:
        hullSize = hullSize - 1
      else:
        break
    hull[hullSize] = offsetValue
    hullSize = hullSize + 1
  hull.setLen(hullSize)
  hullIndex[blockIndex] = hull

proc hullMaximum(blockIndex: int): int64 =
  let lazyValue = blockLazy[blockIndex]
  let hull = hullIndex[blockIndex]
  var lowIndex = 0
  var highIndex = hull.len - 1
  while lowIndex < highIndex:
    let middleIndex = (lowIndex + highIndex) shr 1
    let leftValue = prefixAt(blockIndex, hull[middleIndex]) +
                    lazyValue * int64(hull[middleIndex])
    let rightValue = prefixAt(blockIndex, hull[middleIndex + 1]) +
                     lazyValue * int64(hull[middleIndex + 1])
    if leftValue <= rightValue:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex
  let chosenOffset = hull[lowIndex]
  return prefixAt(blockIndex, chosenOffset) + lazyValue * int64(chosenOffset)

proc updateRange(leftIndex, rightIndex: int; increment: int64) =
  let firstBlock = leftIndex div blockWidth
  let lastBlock = rightIndex div blockWidth
  if firstBlock == lastBlock:
    for position in leftIndex .. rightIndex:
      baseValues[position] = baseValues[position] + increment
    rebuildBlock(firstBlock)
    return
  let firstStop = blockOffsets[firstBlock + 1]
  for position in leftIndex ..< firstStop:
    baseValues[position] = baseValues[position] + increment
  rebuildBlock(firstBlock)
  for blockIndex in firstBlock + 1 ..< lastBlock:
    blockLazy[blockIndex] = blockLazy[blockIndex] + increment
  let lastStart = blockOffsets[lastBlock]
  for position in lastStart .. rightIndex:
    baseValues[position] = baseValues[position] + increment
  rebuildBlock(lastBlock)

proc queryRange(leftIndex, rightIndex: int): int64 =
  let firstBlock = leftIndex div blockWidth
  let lastBlock = rightIndex div blockWidth
  var passedTotal: int64 = 0
  var bestTotal: int64 = -(1 shl 60)
  for blockIndex in 0 ..< firstBlock:
    passedTotal = passedTotal + blockTotals[blockIndex] +
                  blockLazy[blockIndex] * int64(blockOffsets[blockIndex + 1] -
                                                blockOffsets[blockIndex])
  if firstBlock == lastBlock:
    passedTotal = passedTotal +
                  prefixAt(firstBlock, leftIndex - blockOffsets[firstBlock]) +
                  blockLazy[firstBlock] * int64(leftIndex - blockOffsets[firstBlock])
    for position in leftIndex .. rightIndex:
      passedTotal = passedTotal + baseValues[position] + blockLazy[firstBlock]
      if passedTotal > bestTotal:
        bestTotal = passedTotal
    return bestTotal
  passedTotal = passedTotal +
                prefixAt(firstBlock, leftIndex - blockOffsets[firstBlock]) +
                blockLazy[firstBlock] * int64(leftIndex - blockOffsets[firstBlock])
  let firstStop = blockOffsets[firstBlock + 1]
  for position in leftIndex ..< firstStop:
    passedTotal = passedTotal + baseValues[position] + blockLazy[firstBlock]
    if passedTotal > bestTotal:
      bestTotal = passedTotal
  for blockIndex in firstBlock + 1 ..< lastBlock:
    let candidate = passedTotal + hullMaximum(blockIndex)
    if candidate > bestTotal:
      bestTotal = candidate
    passedTotal = passedTotal + blockTotals[blockIndex] +
                  blockLazy[blockIndex] * int64(blockOffsets[blockIndex + 1] -
                                                blockOffsets[blockIndex])
  let lastStart = blockOffsets[lastBlock]
  for position in lastStart .. rightIndex:
    passedTotal = passedTotal + baseValues[position] + blockLazy[lastBlock]
    if passedTotal > bestTotal:
      bestTotal = passedTotal
  return bestTotal

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

sequenceLength = nextInt(inputData, scanPos)
baseValues = newSeq[int64](sequenceLength)
for position in 0 .. sequenceLength - 1:
  baseValues[position] = int64(nextInt(inputData, scanPos))
blockCount = (sequenceLength + blockWidth - 1) div blockWidth
blockOffsets = newSeq[int](blockCount + 1)
blockLazy = newSeq[int64](blockCount)
blockTotals = newSeq[int64](blockCount)
blockPrefix = newSeq[int64](sequenceLength + blockCount + 1)
prefixOffsets = newSeq[int](blockCount + 1)
hullIndex = newSeq[seq[int]](blockCount)
for blockIndex in 0 .. blockCount - 1:
  blockOffsets[blockIndex] = blockIndex * blockWidth
blockOffsets[blockCount] = sequenceLength
prefixOffsets[0] = 0
for blockIndex in 0 .. blockCount - 1:
  prefixOffsets[blockIndex + 1] = prefixOffsets[blockIndex] +
                                  blockOffsets[blockIndex + 1] - blockOffsets[blockIndex] + 1
for blockIndex in 0 .. blockCount - 1:
  rebuildBlock(blockIndex)

let operationCount = nextInt(inputData, scanPos)
for operationIndex in 0 .. operationCount - 1:
  let operationType = nextInt(inputData, scanPos)
  if operationType == 0:
    let updateLeft = nextInt(inputData, scanPos) - 1
    let updateRight = nextInt(inputData, scanPos) - 1
    let increment = int64(nextInt(inputData, scanPos))
    updateRange(updateLeft, updateRight, increment)
  else:
    let queryLeft = nextInt(inputData, scanPos) - 1
    let queryRight = nextInt(inputData, scanPos) - 1
    appendOutput($queryRange(queryLeft, queryRight))
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
