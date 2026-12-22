{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const lastDigitValue = 57
const minusSignValue = 45
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 17
const maxPieceCount = 1005

proc readStdinAll(): string =
  result = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)

proc tryNextInt(inputData: string, scanPos: var int, outValue: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if (byteVal >= firstDigitValue and byteVal <= lastDigitValue) or byteVal == minusSignValue:
      break
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if int(inputData[scanPos]) == minusSignValue:
    isNegative = true
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + (byteVal - firstDigitValue)
    inc scanPos
  if isNegative:
    parsedValue = -parsedValue
  outValue = parsedValue
  result = true

proc appendNonNegInt(outputBuffer: var string, value: int) =
  if value == 0:
    outputBuffer.add '0'
    return
  var digits: array[16, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    let nextRemaining = remaining div 10
    digits[digitCount] = chr(firstDigitValue + (remaining - nextRemaining * 10))
    remaining = nextRemaining
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add digits[digitCount]

proc flushOutput(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc minMovedPieces(
  pieceCount: int,
  slackValues: var array[maxPieceCount, int32],
  tailValues: var array[maxPieceCount, int32]
): int =
  let finalSlack = slackValues[pieceCount - 1]
  if finalSlack < 0:
    return -1
  var tailCount = 0
  let lastInterior = pieceCount - 2
  for pieceIdx in 1 .. lastInterior:
    let curSlack = slackValues[pieceIdx]
    if curSlack < 0 or curSlack > finalSlack:
      continue
    var lowIdx = 0
    var highIdx = tailCount
    while lowIdx < highIdx:
      let midIdx = (lowIdx + highIdx) shr 1
      if tailValues[midIdx] > curSlack:
        highIdx = midIdx
      else:
        lowIdx = midIdx + 1
    tailValues[lowIdx] = curSlack
    if lowIdx == tailCount:
      inc tailCount
  result = lastInterior - tailCount

proc solve() =
  let inputData = readStdinAll()
  var scanPos = 0
  var pieceCount = 0
  var pieceHeight = 0
  var slackValues: array[maxPieceCount, int32]
  var tailValues: array[maxPieceCount, int32]
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  slackValues[0] = 0
  while tryNextInt(inputData, scanPos, pieceCount) and tryNextInt(inputData, scanPos, pieceHeight):
    if pieceCount == -1 and pieceHeight == -1:
      break
    var prefixDist = 0
    var gapDist = 0
    for gapIdx in 1 ..< pieceCount:
      discard tryNextInt(inputData, scanPos, gapDist)
      prefixDist += gapDist
      slackValues[gapIdx] = int32(gapIdx * pieceHeight - prefixDist)
    let movedCount = minMovedPieces(pieceCount, slackValues, tailValues)
    if movedCount < 0:
      outputBuffer.add "-1\n"
    else:
      appendNonNegInt(outputBuffer, movedCount)
      outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)

solve()
