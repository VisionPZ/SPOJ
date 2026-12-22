{.push checks: off.}
{.passC: "-O3".}

const
  maxColumn = 1000000
  readChunkBytes = 1 shl 16
  flushThreshold = 1 shl 18
  spaceCode = 32
  firstDigitCode = ord('0')
  lastDigitCode = ord('9')
  buildLowerCode = ord('b')
  buildUpperCode = ord('B')
  countLowerCode = ord('c')
  countUpperCode = ord('C')

type
  FenwickNode = object
    sumConst: int64
    sumLinear: int64
    sumQuad: int64

var
  treeNodes: array[maxColumn + 1, FenwickNode]
  outputBuffer: string
  digitScratch: array[24, char]

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc skipSpaces(inputData: string, scanPos: var int) {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos

proc nextCommandKind(inputData: string, scanPos: var int): int {.inline.} =
  skipSpaces(inputData, scanPos)
  let totalLen = inputData.len
  if scanPos >= totalLen:
    return 0
  let firstByte = ord(inputData[scanPos])
  while scanPos < totalLen and ord(inputData[scanPos]) > spaceCode:
    inc scanPos
  if firstByte == buildLowerCode or firstByte == buildUpperCode:
    return 1
  if firstByte == countLowerCode or firstByte == countUpperCode:
    return 2
  result = 0

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendAnswer(value: int64) =
  if outputBuffer.len + 32 >= flushThreshold:
    flushOutput()
  var remaining = value
  var digitCount = 0
  if remaining == 0:
    digitScratch[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      let quotient = remaining div 10
      digitScratch[digitCount] = char(firstDigitCode + int(remaining - quotient * 10))
      inc digitCount
      remaining = quotient
  var writeIndex = outputBuffer.len
  outputBuffer.setLen(writeIndex + digitCount + 1)
  var pos = digitCount - 1
  while pos >= 0:
    outputBuffer[writeIndex] = digitScratch[pos]
    inc writeIndex
    dec pos
  outputBuffer[writeIndex] = '\n'

proc addSecondDiff(columnIndex: int, delta: int64) {.inline.} =
  if columnIndex > maxColumn:
    return
  let linearDelta = delta * int64(columnIndex)
  let quadDelta = linearDelta * int64(columnIndex)
  var cursor = columnIndex
  while cursor <= maxColumn:
    treeNodes[cursor].sumConst = treeNodes[cursor].sumConst + delta
    treeNodes[cursor].sumLinear = treeNodes[cursor].sumLinear + linearDelta
    treeNodes[cursor].sumQuad = treeNodes[cursor].sumQuad + quadDelta
    cursor = cursor + (cursor and -cursor)

proc prefixBlocks(limitColumn: int): int64 {.inline.} =
  if limitColumn <= 0:
    return 0
  var totalConst: int64 = 0
  var totalLinear: int64 = 0
  var totalQuad: int64 = 0
  var cursor = limitColumn
  while cursor > 0:
    totalConst = totalConst + treeNodes[cursor].sumConst
    totalLinear = totalLinear + treeNodes[cursor].sumLinear
    totalQuad = totalQuad + treeNodes[cursor].sumQuad
    cursor = cursor - (cursor and -cursor)
  let colVal = int64(limitColumn)
  let doubleSum = (colVal + 1) * (colVal + 2) * totalConst - (colVal * 2 + 3) * totalLinear + totalQuad
  result = doubleSum shr 1

proc applyBuild(centerColumn, widthValue: int) {.inline.} =
  if widthValue <= 0:
    return
  let heightValue = (widthValue + 1) shr 1
  let leftEdge = centerColumn - heightValue + 1
  let rightEdge = centerColumn + heightValue - 1
  if rightEdge < 1 or leftEdge > maxColumn:
    return
  if leftEdge >= 1:
    addSecondDiff(leftEdge, 1)
    if centerColumn + 1 <= maxColumn:
      addSecondDiff(centerColumn + 1, -2)
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)
  elif centerColumn >= 1:
    addSecondDiff(1, int64(2 - leftEdge))
    if maxColumn >= 2:
      addSecondDiff(2, int64(leftEdge - 1))
    if centerColumn + 1 <= maxColumn:
      addSecondDiff(centerColumn + 1, -2)
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)
  else:
    addSecondDiff(1, int64(rightEdge))
    if maxColumn >= 2:
      addSecondDiff(2, int64(-rightEdge - 1))
    if rightEdge + 2 <= maxColumn:
      addSecondDiff(rightEdge + 2, 1)

proc main() =
  let inputData = readAllInput()
  if inputData.len == 0:
    return
  outputBuffer = newStringOfCap(flushThreshold)
  var scanPos = 0
  let operationCount = nextInt(inputData, scanPos)
  for opIndex in 0 ..< operationCount:
    let commandKind = nextCommandKind(inputData, scanPos)
    if commandKind == 0:
      break
    let firstArg = nextInt(inputData, scanPos)
    let secondArg = nextInt(inputData, scanPos)
    if commandKind == 1:
      applyBuild(firstArg, secondArg)
    else:
      var leftColumn = firstArg
      var rightColumn = secondArg
      if leftColumn < 1:
        leftColumn = 1
      if rightColumn > maxColumn:
        rightColumn = maxColumn
      if leftColumn > rightColumn:
        appendAnswer(0)
      else:
        appendAnswer(prefixBlocks(rightColumn) - prefixBlocks(leftColumn - 1))
  flushOutput()

main()
{.pop.}
