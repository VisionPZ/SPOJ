{.push checks: off.}
{.passC: "-O3".}

const
  maxLimit = 205
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  letterCosts: array[maxLimit, int64]
  frontierBuffers: array[2, array[maxLimit, int64]]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc sortCosts(count: int) =
  var gap = count div 2
  while gap > 0:
    for idx in gap ..< count:
      let key = letterCosts[idx]
      var pos = idx
      while pos >= gap and letterCosts[pos - gap] > key:
        letterCosts[pos] = letterCosts[pos - gap]
        pos -= gap
      letterCosts[pos] = key
    gap = gap div 2

proc solveCase(wordCount, alphaSize: int): int64 =
  if wordCount <= 1:
    return 0'i64
  sortCosts(alphaSize)
  let usedChars = if alphaSize < wordCount: alphaSize else: wordCount
  var curSide = 0
  var frontierLen = 1
  frontierBuffers[curSide][0] = 0'i64
  var hasBest = false
  var bestCost = 0'i64
  let cheapestLetter = letterCosts[0]

  for stepIdx in 0 .. wordCount - 2:
    let expandCost = frontierBuffers[curSide][0]
    if frontierLen == wordCount and cheapestLetter >= frontierBuffers[curSide][wordCount - 1] - expandCost:
      break
    let nextSide = 1 - curSide
    var oldIdx = 1
    var charIdx = 0
    var nextLen = 0
    var sumCost = 0'i64
    while nextLen < wordCount and (oldIdx < frontierLen or charIdx < usedChars):
      var picked = 0'i64
      if oldIdx < frontierLen:
        if charIdx >= usedChars:
          picked = frontierBuffers[curSide][oldIdx]
          inc oldIdx
        else:
          let oldVal = frontierBuffers[curSide][oldIdx]
          let newVal = expandCost + letterCosts[charIdx]
          if oldVal <= newVal:
            picked = oldVal
            inc oldIdx
          else:
            picked = newVal
            inc charIdx
      else:
        picked = expandCost + letterCosts[charIdx]
        inc charIdx
      frontierBuffers[nextSide][nextLen] = picked
      sumCost += picked
      inc nextLen
    curSide = nextSide
    frontierLen = nextLen
    if frontierLen == wordCount:
      if not hasBest or sumCost < bestCost:
        bestCost = sumCost
        hasBest = true

  result = bestCost

proc main() =
  var rawWords = 0'i64
  var rawAlpha = 0'i64
  while readNextInt64(rawWords) and readNextInt64(rawAlpha):
    if rawWords == 0'i64 and rawAlpha == 0'i64:
      break
    let wordCount = int(rawWords)
    let alphaSize = int(rawAlpha)
    for charIdx in 0 ..< alphaSize:
      var costVal = 0'i64
      discard readNextInt64(costVal)
      letterCosts[charIdx] = costVal
    writeIntLine(solveCase(wordCount, alphaSize))
  flushOutput()

main()
