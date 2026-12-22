{.push checks: off.}
{.passC: "-O3".}

const
  moduloValue: uint64 = 1000000007'u64
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  chunkLimit = 16
  maxFullHeight = 8

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (int(inputData[scanPos]) < firstDigitValue or int(inputData[scanPos]) > firstDigitValue + 9):
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value

proc appendFlush(outputBuffer: var string, value: uint64) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var queryNodes = newSeq[int](caseCount)
var queryHeights = newSeq[int](caseCount)
var atMostCurrent = newSeq[uint64](caseCount)
var atMostPrevious = newSeq[uint64](caseCount)
var maxNodes = 0
var maxHeight = 0

for queryIndex in 0 ..< caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  let targetHeight = nextInt(inputData, scanPos)
  queryNodes[queryIndex] = nodeCount
  queryHeights[queryIndex] = targetHeight
  if targetHeight == 0:
    if nodeCount == 1:
      atMostCurrent[queryIndex] = 1'u64
  elif targetHeight < nodeCount:
    if nodeCount > maxNodes:
      maxNodes = nodeCount
    if targetHeight > maxHeight:
      maxHeight = targetHeight

if maxHeight > 0 and maxNodes >= 2:
  var prevRow = newSeq[uint64](maxNodes + 1)
  var currRow = newSeq[uint64](maxNodes + 1)
  prevRow[0] = 1'u64
  prevRow[1] = 1'u64
  currRow[0] = 1'u64
  currRow[1] = 1'u64

  for height in 1 .. maxHeight:
    let maxChildNodes = if height <= maxFullHeight + 1: (1 shl height) - 1 else: maxNodes
    let maxCurrentNodes = if height <= maxFullHeight: (1 shl (height + 1)) - 1 else: maxNodes
    let upperNodes = if maxCurrentNodes < maxNodes: maxCurrentNodes else: maxNodes
    for nodeCount in 2 .. upperNodes:
      if nodeCount <= height:
        currRow[nodeCount] = prevRow[nodeCount]
      else:
        let halfCount = nodeCount div 2
        var lowLeft = nodeCount - 1 - maxChildNodes
        if lowLeft < 0:
          lowLeft = 0
        var sumPairs: uint64 = 0'u64
        var chunkCount = 0
        for leftSize in lowLeft ..< halfCount:
          sumPairs = sumPairs + prevRow[leftSize] * prevRow[nodeCount - 1 - leftSize]
          inc chunkCount
          if chunkCount == chunkLimit:
            sumPairs = sumPairs mod moduloValue
            chunkCount = 0
        sumPairs = (sumPairs mod moduloValue) * 2'u64
        if (nodeCount and 1) == 1:
          let midValue = prevRow[halfCount]
          sumPairs = sumPairs + midValue * midValue
        currRow[nodeCount] = sumPairs mod moduloValue
    swap(prevRow, currRow)
    for queryIndex in 0 ..< caseCount:
      let targetHeight = queryHeights[queryIndex]
      let nodeCount = queryNodes[queryIndex]
      if targetHeight < nodeCount:
        if targetHeight == height:
          atMostCurrent[queryIndex] = prevRow[nodeCount]
        elif targetHeight == height + 1:
          atMostPrevious[queryIndex] = prevRow[nodeCount]

var outputBuffer = ""
for queryIndex in 0 ..< caseCount:
  let answer = (atMostCurrent[queryIndex] + moduloValue - atMostPrevious[queryIndex]) mod moduloValue
  appendFlush(outputBuffer, answer)

if outputBuffer.len > 0:
  stdout.write outputBuffer
