{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const centsMultiplier = 100'i64
const doubleCentsMultiplier = 200'i64
const roundingScaleFactor = 40000'i64

proc readAllStdin(): string =
  var readChunk = newString(readChunkBytes)
  var inputData = ""
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr readChunk[0], bytesRead)
  inputData

proc skipWhitespace(inputData: string, scanPos: var int) {.inline.} =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(inputData: string, scanPos: var int): int64 {.inline.} =
  skipWhitespace(inputData, scanPos)
  var isNegative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitCode)
    inc scanPos
  if isNegative:
    return -parsedValue
  parsedValue

proc nextChar(inputData: string, scanPos: var int): char {.inline.} =
  skipWhitespace(inputData, scanPos)
  if scanPos >= inputData.len:
    return '\0'
  let tokenChar = inputData[scanPos]
  inc scanPos
  tokenChar

proc integerSqrt(value: int64): int64 =
  if value <= 0'i64:
    return 0'i64
  var bit: int64 = 1'i64 shl 62
  while bit > value:
    bit = bit shr 2
  var remaining = value
  var root = 0'i64
  while bit != 0'i64:
    let trial = root + bit
    if remaining >= trial:
      remaining = remaining - trial
      root = (root shr 1) + bit
    else:
      root = root shr 1
    bit = bit shr 2
  root

proc computeMaxSquare(
  northRadii: seq[int64],
  northCount: int,
  northFirstProtrudes: bool,
  southRadii: seq[int64],
  southCount: int,
  southFirstProtrudes: bool
): int64 =
  if northCount == 0 or southCount == 0:
    return 0'i64
  var northIndex = 0
  var southIndex = 0
  var northLeft = 0'i64
  var southLeft = 0'i64
  var northRight = northRadii[0] * 2'i64
  var southRight = southRadii[0] * 2'i64
  var northProtrudes = northFirstProtrudes
  var southProtrudes = southFirstProtrudes
  var bestSquare = 0'i64
  while northIndex < northCount and southIndex < southCount:
    if northProtrudes and southProtrudes:
      let northRadius = northRadii[northIndex]
      let southRadius = southRadii[southIndex]
      let northCenter = northLeft + northRadius
      let southCenter = southLeft + southRadius
      let radiusSum = northRadius + southRadius
      let centerDiff = northCenter - southCenter
      let candidateSquare = radiusSum * radiusSum - centerDiff * centerDiff
      if candidateSquare > bestSquare:
        bestSquare = candidateSquare
    if northRight < southRight:
      inc northIndex
      northProtrudes = not northProtrudes
      if northIndex < northCount:
        northLeft = northRight
        northRight = northLeft + northRadii[northIndex] * 2'i64
    elif southRight < northRight:
      inc southIndex
      southProtrudes = not southProtrudes
      if southIndex < southCount:
        southLeft = southRight
        southRight = southLeft + southRadii[southIndex] * 2'i64
    else:
      inc northIndex
      inc southIndex
      northProtrudes = not northProtrudes
      southProtrudes = not southProtrudes
      if northIndex < northCount:
        northLeft = northRight
        northRight = northLeft + northRadii[northIndex] * 2'i64
      if southIndex < southCount:
        southLeft = southRight
        southRight = southLeft + southRadii[southIndex] * 2'i64
  bestSquare

proc appendRoundedDistance(
  outputBuffer: var string,
  riverWidth: int64,
  bestSquare: int64
) =
  let scaledTarget = bestSquare * roundingScaleFactor
  let rootFloor = integerSqrt(scaledTarget)
  let adjustedRoot = if rootFloor * rootFloor == scaledTarget: rootFloor - 1'i64 else: rootFloor
  let roundedCents = (riverWidth * doubleCentsMultiplier - adjustedRoot) div 2'i64
  let wholePart = roundedCents div centsMultiplier
  let fracPart = roundedCents mod centsMultiplier
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 10'i64:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  var northRadii = newSeq[int64]()
  var southRadii = newSeq[int64]()
  var outputBuffer = ""
  while true:
    skipWhitespace(inputData, scanPos)
    if scanPos >= inputData.len:
      break
    let riverWidth = nextInt(inputData, scanPos)
    if riverWidth < 0'i64:
      break
    let northCount = int(nextInt(inputData, scanPos))
    let northFirstChar = nextChar(inputData, scanPos)
    let northFirstProtrudes = northFirstChar == 'S'
    northRadii.setLen(northCount)
    for i in 0 ..< northCount:
      northRadii[i] = nextInt(inputData, scanPos)
    let southCount = int(nextInt(inputData, scanPos))
    let southFirstChar = nextChar(inputData, scanPos)
    let southFirstProtrudes = southFirstChar == 'N'
    southRadii.setLen(southCount)
    for i in 0 ..< southCount:
      southRadii[i] = nextInt(inputData, scanPos)
    let bestSquare = computeMaxSquare(
      northRadii,
      northCount,
      northFirstProtrudes,
      southRadii,
      southCount,
      southFirstProtrudes
    )
    appendRoundedDistance(outputBuffer, riverWidth, bestSquare)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
