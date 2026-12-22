{.push checks: off.}
{.passC: "-O3".}

const
  maxDimension = 1000
  maxSemiPerimeter = maxDimension * 2
  inputBlockBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  asciiZero = 48
  asciiNine = 57
  asciiSpace = 32
  asciiDot = 46
  asciiHash = 35

var
  inputBuffer: array[inputBlockBytes, char]
  inputPos = 0
  inputLen = 0
  columnHeights: array[maxDimension, int32]
  stackHeights: array[maxDimension, int32]
  stackCols: array[maxDimension, int32]
  stackDiffs: array[maxDimension, int32]
  semiCounts: array[maxSemiPerimeter + 1, int32]

proc nextByte(): int =
  if inputPos >= inputLen:
    inputLen = readBuffer(stdin, addr inputBuffer[0], inputBlockBytes)
    inputPos = 0
    if inputLen <= 0:
      return -1
  result = ord(inputBuffer[inputPos])
  inc(inputPos)

proc nextInt(): int =
  var ch = nextByte()
  while ch >= 0 and ch <= asciiSpace:
    ch = nextByte()
  if ch < 0:
    return 0
  var parsed = 0
  while ch >= asciiZero and ch <= asciiNine:
    parsed = parsed * 10 + (ch - asciiZero)
    ch = nextByte()
  if ch >= 0 and inputPos > 0:
    dec(inputPos)
  result = parsed

proc nextGridCell(): int =
  var ch = nextByte()
  while ch >= 0 and ch != asciiDot and ch != asciiHash:
    ch = nextByte()
  result = ch

proc appendInt(outputBuffer: var string, value: int32) =
  if value == 0'i32:
    outputBuffer.add('0')
    return
  var digits: array[12, char]
  var remaining = value
  var digitCount = 0
  while remaining > 0'i32:
    let quotient = remaining div 10'i32
    let digitVal = remaining - quotient * 10'i32
    digits[digitCount] = chr(int(digitVal) + asciiZero)
    inc(digitCount)
    remaining = quotient
  while digitCount > 0:
    dec(digitCount)
    outputBuffer.add(digits[digitCount])

proc flushIfNeeded(outputBuffer: var string) =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solveCase(outputBuffer: var string) =
  let rowCount = nextInt()
  let colCount = nextInt()
  if rowCount <= 0 or colCount <= 0:
    return

  for colIdx in 0..<colCount:
    columnHeights[colIdx] = 0'i32

  let maxSemi = rowCount + colCount
  for semi in 2..maxSemi:
    semiCounts[semi] = 0'i32

  for rowIdx in 0..<rowCount:
    var stackSize = 0
    for colIdx in 0..<colCount:
      let cell = nextGridCell()
      if cell == asciiHash:
        columnHeights[colIdx] = 0'i32
        stackSize = 0
      else:
        let curHeight = columnHeights[colIdx] + 1'i32
        columnHeights[colIdx] = curHeight
        var startCol = int32(colIdx)
        while stackSize > 0 and curHeight <= stackHeights[stackSize - 1]:
          dec(stackSize)
          startCol = stackCols[stackSize]
        let curDiff = curHeight - startCol
        if stackSize == 0 or curDiff > stackDiffs[stackSize - 1]:
          stackHeights[stackSize] = curHeight
          stackCols[stackSize] = startCol
          stackDiffs[stackSize] = curDiff
          inc(stackSize)
        let bestSemi = int(stackDiffs[stackSize - 1]) + colIdx + 1
        inc(semiCounts[bestSemi])

  for semi in 2..maxSemi:
    let count = semiCounts[semi]
    if count > 0'i32:
      appendInt(outputBuffer, count)
      outputBuffer.add(' ')
      outputBuffer.add('x')
      outputBuffer.add(' ')
      appendInt(outputBuffer, int32(semi * 2))
      outputBuffer.add('\n')
      flushIfNeeded(outputBuffer)

proc main() =
  let caseCount = nextInt()
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0..<caseCount:
    solveCase(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
