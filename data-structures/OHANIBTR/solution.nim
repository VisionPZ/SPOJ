{.push checks: off.}
{.passC: "-O3".}

const inputChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const stackCapacity = 32

proc readAllInput(): string =
  result = newStringOfCap(inputChunkBytes)
  var chunk = newString(inputChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], inputChunkBytes)
    if bytesRead == 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(inputData[scanPos]) - firstDigitValue
    inc(scanPos)
  return parsedValue

proc findLongestIncreasing(inputData: string, scanPos: var int, nodeCount: int,
                           lisTails: var seq[int32]): int =
  var lisLength = 0
  for itemIdx in 0 ..< nodeCount:
    let currentValue = int32(nextInt(inputData, scanPos))
    if lisLength == 0 or currentValue > lisTails[lisLength - 1]:
      lisTails[lisLength] = currentValue
      inc(lisLength)
    else:
      var leftIndex = 0
      var rightIndex = lisLength - 1
      while leftIndex < rightIndex:
        let midIndex = (leftIndex + rightIndex) shr 1
        if lisTails[midIndex] < currentValue:
          leftIndex = midIndex + 1
        else:
          rightIndex = midIndex
      lisTails[leftIndex] = currentValue
  return lisLength

proc buildCompleteBstParents(nodeCount: int, nodeValue: var seq[int32],
                             parentValue: var seq[int32]) =
  var visitStack: array[stackCapacity, int]
  var stackTop = 0
  var currentNode = 1
  var nextValue = 1
  while currentNode <= nodeCount or stackTop > 0:
    while currentNode <= nodeCount:
      visitStack[stackTop] = currentNode
      inc(stackTop)
      currentNode = currentNode shl 1
    dec(stackTop)
    let visitedNode = visitStack[stackTop]
    nodeValue[visitedNode] = int32(nextValue)
    inc(nextValue)
    currentNode = (visitedNode shl 1) + 1
  parentValue[int(nodeValue[1])] = -1'i32
  for nodeIdx in 2 .. nodeCount:
    parentValue[int(nodeValue[nodeIdx])] = nodeValue[nodeIdx shr 1]

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var lisTails = newSeq[int32](0)
  var nodeValue = newSeq[int32](0)
  var parentValue = newSeq[int32](0)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseNumber in 1 .. testCount:
    let nodeCount = nextInt(inputData, scanPos)
    if nodeCount > lisTails.len:
      lisTails.setLen(nodeCount)
    if nodeCount + 1 > nodeValue.len:
      nodeValue.setLen(nodeCount + 1)
      parentValue.setLen(nodeCount + 1)
    let lisLength = findLongestIncreasing(inputData, scanPos, nodeCount, lisTails)
    let minimumMoves = nodeCount - lisLength
    buildCompleteBstParents(nodeCount, nodeValue, parentValue)
    outputBuffer.add("Case ")
    outputBuffer.add($caseNumber)
    outputBuffer.add(":\nMinimum Move: ")
    outputBuffer.add($minimumMoves)
    outputBuffer.add('\n')
    for value in 1 .. nodeCount:
      if value > 1:
        outputBuffer.add(' ')
      outputBuffer.add($parentValue[value])
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
