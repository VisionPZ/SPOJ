{.push checks: off.}
{.passC: "-O3".}

const maxBreadth = 1000
const firstDigitValue = 48
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const totalEntries = (maxBreadth * (maxBreadth + 1)) div 2

proc buildRowStarts(): array[maxBreadth + 1, int] =
  var offset = 0
  for breadth in 1 .. maxBreadth:
    result[breadth] = offset
    offset += breadth

proc buildPrefixTable(rowStarts: array[maxBreadth + 1, int]): seq[int32] =
  var stepTable = newSeq[int32](totalEntries)
  result = newSeq[int32](totalEntries)
  for breadth in 2 .. maxBreadth:
    let baseIdx = rowStarts[breadth]
    var runningSum: int32 = 0
    for remLen in 1 .. breadth - 1:
      let quotVal = breadth div remLen
      let nextRem = breadth - quotVal * remLen
      let countVal = int32(quotVal) + stepTable[rowStarts[remLen] + nextRem]
      stepTable[baseIdx + remLen] = countVal
      runningSum += countVal
      result[baseIdx + remLen] = runningSum

let rowStarts = buildRowStarts()
let prefixTable = buildPrefixTable(rowStarts)

proc prefixSquares(breadth: int64, limitLen: int64, rowBase: int): int64 {.inline.} =
  let fullBlocks = limitLen div breadth
  let tailLen = limitLen - fullBlocks * breadth
  let fullSum = int64(prefixTable[rowBase + int(breadth) - 1])
  let tailSum = int64(prefixTable[rowBase + int(tailLen)])
  let blockPairs = (fullBlocks * (fullBlocks - 1)) div 2
  return breadth * blockPairs + fullBlocks * (fullSum + tailLen + 1) + tailSum

proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalLen = 0
  while true:
    let freeBytes = result.len - totalLen
    let gotBytes = stdin.readBuffer(addr result[totalLen], freeBytes)
    if gotBytes == 0:
      result.setLen(totalLen)
      return
    totalLen += gotBytes
    if totalLen == result.len:
      result.setLen(result.len * 2)

proc nextInt(inputData: string, scanPos: var int): int64 {.inline.} =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  return value

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIdx in 0 .. caseCount - 1:
    let minLen = nextInt(inputData, scanPos)
    let maxLen = nextInt(inputData, scanPos)
    let minBreadth = int(nextInt(inputData, scanPos))
    let maxBreadthQuery = int(nextInt(inputData, scanPos))
    let prevLen = minLen - 1
    var totalChildren: int64 = 0
    for curBreadth in minBreadth .. maxBreadthQuery:
      let rowBase = rowStarts[curBreadth]
      let breadthVal = int64(curBreadth)
      totalChildren += prefixSquares(breadthVal, maxLen, rowBase) - prefixSquares(breadthVal, prevLen, rowBase)
    outputBuffer.add($totalChildren)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
