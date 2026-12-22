{.push checks: off.}
{.passC: "-O3".}

const
  MaxDiamondSize = 51
  MaxGridSide = 2 * MaxDiamondSize - 1
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  FirstDigitValue = 48

var
  diamondGrid: array[MaxGridSide, array[MaxGridSide, int8]]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch >= '0' and ch <= '9':
      break
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (int(ch) - FirstDigitValue)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  parsed = value
  result = true

proc readNextDigit(): int8 =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0'i8
    ch = inputBuf[inputPos]
    inc inputPos
    if ch >= '0' and ch <= '9':
      return int8(int(ch) - FirstDigitValue)

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var digits: array[16, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = char(FirstDigitValue + (remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digits[digitCount]
    inc outputPos

proc appendCaseResult(caseIndex, enhanceCost: int) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  const prefix = "Case #"
  for charIndex in 0 ..< prefix.len:
    outputBuf[outputPos] = prefix[charIndex]
    inc outputPos
  appendInt(caseIndex)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(enhanceCost)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc isHorizontalAxisValid(size, centerCol: int): bool =
  let lastIdx = 2 * size - 2
  for row in 0 .. lastIdx:
    let rowDigits = if row < size: row + 1 else: lastIdx - row + 1
    let firstCol = size - rowDigits
    let lastCol = size + rowDigits - 2
    let mirroredStart = 2 * centerCol - lastCol
    var col = if firstCol > mirroredStart: firstCol else: mirroredStart
    while col < centerCol:
      if diamondGrid[row][col] != diamondGrid[row][2 * centerCol - col]:
        return false
      col += 2
  result = true

proc isVerticalAxisValid(size, centerRow: int): bool =
  let lastIdx = 2 * size - 2
  for col in 0 .. lastIdx:
    let colDigits = if col < size: col + 1 else: lastIdx - col + 1
    let firstRow = size - colDigits
    let lastRow = size + colDigits - 2
    let mirroredStart = 2 * centerRow - lastRow
    var row = if firstRow > mirroredStart: firstRow else: mirroredStart
    while row < centerRow:
      if diamondGrid[row][col] != diamondGrid[2 * centerRow - row][col]:
        return false
      row += 2
  result = true

proc solveCase(size: int): int =
  let lastIdx = 2 * size - 2
  let midIdx = size - 1
  for row in 0 .. lastIdx:
    let rowDigits = if row < size: row + 1 else: lastIdx - row + 1
    let firstCol = size - rowDigits
    for offset in 0 ..< rowDigits:
      diamondGrid[row][firstCol + 2 * offset] = readNextDigit()
  var bestRowShift = midIdx
  for shift in 0 .. midIdx:
    if isVerticalAxisValid(size, midIdx - shift) or
        (shift > 0 and isVerticalAxisValid(size, midIdx + shift)):
      bestRowShift = shift
      break
  var bestColShift = midIdx
  for shift in 0 .. midIdx:
    if isHorizontalAxisValid(size, midIdx - shift) or
        (shift > 0 and isHorizontalAxisValid(size, midIdx + shift)):
      bestColShift = shift
      break
  let expandedSize = size + bestRowShift + bestColShift
  result = expandedSize * expandedSize - size * size

proc main() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIndex in 1 .. caseCount:
    var diamondSize = 0
    if not readNextInt(diamondSize):
      break
    let enhanceCost = solveCase(diamondSize)
    appendCaseResult(caseIndex, enhanceCost)
  flushOutput()

main()
