{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  ratioNumerator = 5'i64
  ratioDenominator = 4'i64

proc readAllInput(): string =
  var capacity = readChunkBytes
  var inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > capacity:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  result = value

proc appendPair(outputBuffer: var string, heightValue, widthValue: int64) =
  outputBuffer.add($heightValue)
  outputBuffer.add(' ')
  outputBuffer.add($widthValue)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc considerCandidate(candHeight, candWidth: int64,
                       bestArea, bestHeight, bestWidth: var int64) =
  let candArea = candHeight * candWidth
  if candArea > bestArea or (candArea == bestArea and candHeight > bestHeight):
    bestArea = candArea
    bestHeight = candHeight
    bestWidth = candWidth

proc findBestCut(sheetHeight, sheetWidth: int64,
                 bestHeight, bestWidth: var int64) =
  var bestArea: int64 = 0
  bestHeight = 0
  bestWidth = 0
  var fixedSide: int64 = 1
  while fixedSide <= sheetHeight:
    let scaledLimit = (fixedSide * ratioNumerator) div ratioDenominator
    let candWidth = if scaledLimit < sheetWidth: scaledLimit else: sheetWidth
    if candWidth >= 1 and fixedSide * ratioDenominator <= candWidth * ratioNumerator:
      considerCandidate(fixedSide, candWidth, bestArea, bestHeight, bestWidth)
    if fixedSide > sheetHeight div 2:
      break
    fixedSide = fixedSide shl 1
  fixedSide = 1
  while fixedSide <= sheetWidth:
    let scaledLimit = (fixedSide * ratioNumerator) div ratioDenominator
    let candHeight = if scaledLimit < sheetHeight: scaledLimit else: sheetHeight
    if candHeight >= 1 and fixedSide * ratioDenominator <= candHeight * ratioNumerator:
      considerCandidate(candHeight, fixedSide, bestArea, bestHeight, bestWidth)
    if fixedSide > sheetWidth div 2:
      break
    fixedSide = fixedSide shl 1

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt64(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var bestHeight: int64 = 0
  var bestWidth: int64 = 0
  var caseIdx: int64 = 0
  while caseIdx < testCount:
    let sheetHeight = nextInt64(inputData, scanPos)
    let sheetWidth = nextInt64(inputData, scanPos)
    findBestCut(sheetHeight, sheetWidth, bestHeight, bestWidth)
    appendPair(outputBuffer, bestHeight, bestWidth)
    inc caseIdx
  flushBuffer(outputBuffer)

solve()
