{.push checks: off.}
{.passC: "-O3".}

const
  maxNum = 1_000_000
  maxRoot = 1000
  maxSecondTerm = maxRoot + 1
  caseCount = 5
  maxQueryIndex = 5000
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  casePrefix = "Test Case :#"
  queryPrefix = "Query :#"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  isPrime: array[maxSecondTerm + 1, bool]
  prefixCounts: array[caseCount + 1, array[maxRoot + 1, uint8]]
  digitChars: array[maxQueryIndex + 1, array[4, char]]
  digitLens: array[maxQueryIndex + 1, uint8]
  floorSqrtTable: array[maxNum + 2, uint16]

proc initTables() =
  for val in 2 .. maxSecondTerm:
    isPrime[val] = true
  var factor = 2
  while factor * factor <= maxSecondTerm:
    if isPrime[factor]:
      var multiple = factor * factor
      while multiple <= maxSecondTerm:
        isPrime[multiple] = false
        multiple += factor
    inc factor

  for root in 1 .. maxRoot:
    let firstTerm = root - 1
    let secondTerm = root + 1
    let firstPrime = isPrime[firstTerm]
    let secondPrime = isPrime[secondTerm]
    for kind in 1 .. caseCount:
      prefixCounts[kind][root] = prefixCounts[kind][root - 1]
    if firstPrime and not secondPrime:
      inc prefixCounts[1][root]
    elif not firstPrime and secondPrime:
      inc prefixCounts[2][root]
    elif firstPrime and secondPrime:
      inc prefixCounts[3][root]
    if firstPrime:
      inc prefixCounts[4][root]
    if secondPrime:
      inc prefixCounts[5][root]

  var root = 0
  for shifted in 0 .. maxNum + 1:
    while (root + 1) * (root + 1) <= shifted:
      inc root
    floorSqrtTable[shifted] = uint16(root)

  for num in 0 .. maxQueryIndex:
    var rev: array[4, char]
    var count = 0
    var rem = num
    if rem == 0:
      rev[0] = '0'
      count = 1
    else:
      while rem > 0:
        let quot = rem div 10
        rev[count] = char(firstDigitCode + (rem - quot * 10))
        inc count
        rem = quot
    digitLens[num] = uint8(count)
    for pos in 0 ..< count:
      digitChars[num][pos] = rev[count - 1 - pos]

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  parsed = acc
  return true

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendText(text: static[string]) {.inline.} =
  for pos in 0 ..< text.len:
    outputBuf[outputPos] = text[pos]
    inc outputPos

proc appendSmallInt(value: int) {.inline.} =
  let count = int(digitLens[value])
  for pos in 0 ..< count:
    outputBuf[outputPos] = digitChars[value][pos]
    inc outputPos

proc writeCaseHeader(caseIdx: int) {.inline.} =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendText(casePrefix)
  appendSmallInt(caseIdx)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeQueryAnswer(queryIdx: int; answer: int) {.inline.} =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendText(queryPrefix)
  appendSmallInt(queryIdx)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendSmallInt(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc main() =
  initTables()
  var caseTotal = 0
  if not readNextInt(caseTotal):
    return
  for caseIdx in 1 .. caseTotal:
    var queryTotal = 0
    if not readNextInt(queryTotal):
      break
    writeCaseHeader(caseIdx)
    for queryIdx in 1 .. queryTotal:
      var kind = 0
      var lowBound = 0
      var highBound = 0
      discard readNextInt(kind)
      discard readNextInt(lowBound)
      discard readNextInt(highBound)
      var answer = 0
      if lowBound <= highBound and lowBound <= maxNum and kind >= 1 and kind <= caseCount:
        let clampedHigh = if highBound > maxNum: maxNum else: highBound
        let shiftedLow = lowBound + 1
        var lowRoot = int(floorSqrtTable[shiftedLow])
        if lowRoot * lowRoot < shiftedLow:
          inc lowRoot
        let highRoot = int(floorSqrtTable[clampedHigh + 1])
        if highRoot >= lowRoot:
          answer = int(prefixCounts[kind][highRoot]) - int(prefixCounts[kind][lowRoot - 1])
      writeQueryAnswer(queryIdx, answer)
  flushOutput()

main()
