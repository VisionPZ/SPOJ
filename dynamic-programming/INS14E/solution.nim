{.push checks: off.}
{.passC: "-O3".}

const
  maxDim = 500
  maxCells = maxDim * maxDim
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  decimalScale = 1000000'u64
  lowMask32 = 0xFFFFFFFF'u64
  halfBit64 = 1'u64 shl 63

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  cellValues: array[maxCells, int32]
  dpHi: array[maxDim, uint64]
  dpLo: array[maxDim, uint64]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc = ord(ch) - firstDigitCode
  while true:
    if not nextByte(ch):
      break
    if ch < '0' or ch > '9':
      break
    acc = acc * 10 + (ord(ch) - firstDigitCode)
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeFixed6(hiVal, loVal: uint64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  let loLow = loVal and lowMask32
  let loHigh = loVal shr 32
  let prodLow = loLow * decimalScale
  let prodMid = loHigh * decimalScale + (prodLow shr 32)
  let fracInt = prodMid shr 32
  let fracRem = (prodMid shl 32) or (prodLow and lowMask32)
  var intPart = hiVal
  var decPart = fracInt
  if fracRem > halfBit64 or (fracRem == halfBit64 and (decPart and 1'u64) == 1'u64):
    inc decPart
    if decPart == decimalScale:
      decPart = 0'u64
      inc intPart
  if intPart == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[24, char]
    var digitCount = 0
    var rem = intPart
    while rem > 0'u64:
      let quot = rem div 10'u64
      revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'u64))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '.'
  inc outputPos
  var fracDigits: array[6, char]
  var fracRemDigits = decPart
  for digitPos in countdown(5, 0):
    let quot = fracRemDigits div 10'u64
    fracDigits[digitPos] = char(firstDigitCode + int(fracRemDigits - quot * 10'u64))
    fracRemDigits = quot
  for digitPos in 0 .. 5:
    outputBuf[outputPos] = fracDigits[digitPos]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc lessFixed(leftHi, leftLo, rightHi, rightLo: uint64): bool {.inline.} =
  leftHi < rightHi or (leftHi == rightHi and leftLo < rightLo)

proc solveGrid(rowCount, colCount: int) =
  let totalCells = rowCount * colCount
  for cellIndex in 0 ..< totalCells:
    var value = 0
    discard readNextInt(value)
    cellValues[cellIndex] = int32(value)
  let lastRowOffset = (rowCount - 1) * colCount
  let lastCol = colCount - 1
  dpHi[lastCol] = uint64(cellValues[lastRowOffset + lastCol])
  dpLo[lastCol] = 0'u64
  for colIndex in countdown(lastCol - 1, 0):
    dpHi[colIndex] = dpHi[colIndex + 1] + uint64(cellValues[lastRowOffset + colIndex])
    dpLo[colIndex] = 0'u64
  for rowIndex in countdown(rowCount - 2, 0):
    let rowOffset = rowIndex * colCount
    var diagHi = dpHi[lastCol]
    var diagLo = dpLo[lastCol]
    dpHi[lastCol] = diagHi + uint64(cellValues[rowOffset + lastCol])
    dpLo[lastCol] = diagLo
    for colIndex in countdown(lastCol - 1, 0):
      let rightHi = dpHi[colIndex + 1]
      let rightLo = dpLo[colIndex + 1]
      let downHi = dpHi[colIndex]
      let downLo = dpLo[colIndex]
      var minHi = rightHi
      var minLo = rightLo
      var maxHi = downHi
      var maxLo = downLo
      if lessFixed(maxHi, maxLo, minHi, minLo):
        let swapHi = minHi
        let swapLo = minLo
        minHi = maxHi
        minLo = maxLo
        maxHi = swapHi
        maxLo = swapLo
      if lessFixed(diagHi, diagLo, minHi, minLo):
        minHi = diagHi
        minLo = diagLo
      elif lessFixed(maxHi, maxLo, diagHi, diagLo):
        maxHi = diagHi
        maxLo = diagLo
      diagHi = downHi
      diagLo = downLo
      let sumLo = minLo + maxLo
      let carry = if sumLo < minLo: 1'u64 else: 0'u64
      let sumHi = minHi + maxHi + carry
      var avgLo = (sumLo shr 1) or (sumHi shl 63)
      var avgHi = sumHi shr 1
      if (sumLo and 1'u64) == 1'u64 and (avgLo and 1'u64) == 1'u64:
        inc avgLo
        if avgLo == 0'u64:
          inc avgHi
      dpHi[colIndex] = avgHi + uint64(cellValues[rowOffset + colIndex])
      dpLo[colIndex] = avgLo
  writeFixed6(dpHi[0], dpLo[0])

proc main() =
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1 .. testCaseCount:
    var rowCount = 0
    var colCount = 0
    discard readNextInt(rowCount)
    discard readNextInt(colCount)
    solveGrid(rowCount, colCount)
  flushOutput()

main()
