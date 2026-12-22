{.push checks: off.}
{.passC: "-O3".}

const
  ModValue = 1_000_000_007'i32
  BufSize = 1 shl 18
  FlushMargin = 40
  FirstDigitCode = 48
  CasePrefix = "Case #"

var
  inputBuf: array[BufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[BufSize, char]
  outputPos: int
  digitBuf: array[12, char]

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    inputPos = 0
    inputLen = readBuffer(stdin, addr inputBuf[0], BufSize)
    if inputLen <= 0:
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  result = true

proc readInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - FirstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  result = true

proc flushOut() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc putChar(ch: char) {.inline.} =
  outputBuf[outputPos] = ch
  inc outputPos

proc putInt(value: int32) =
  var rem = value
  if rem == 0'i32:
    putChar('0')
    return
  var digitLen = 0
  while rem > 0'i32:
    let nextRem = rem div 10'i32
    digitBuf[digitLen] = char(FirstDigitCode + int(rem - nextRem * 10'i32))
    inc digitLen
    rem = nextRem
  while digitLen > 0:
    dec digitLen
    putChar(digitBuf[digitLen])

proc putCaseLine(caseNum: int32; answerVal: int32) =
  if outputPos + FlushMargin > BufSize:
    flushOut()
  for ch in CasePrefix:
    putChar(ch)
  putInt(caseNum)
  putChar(':')
  putChar(' ')
  putInt(answerVal)
  putChar('\n')

proc addMod(target: var int32; delta: int32) {.inline.} =
  var sumVal = target + delta
  if sumVal >= ModValue:
    sumVal -= ModValue
  target = sumVal

proc subMod(target: var int32; delta: int32) {.inline.} =
  var diffVal = target - delta
  if diffVal < 0'i32:
    diffVal += ModValue
  target = diffVal

proc computeAnswers(maxLimit: int): seq[int32] =
  result = newSeq[int32](maxLimit + 1)
  var curSeq = newSeq[int32](maxLimit + 1)
  var binomSeq = newSeq[int32](maxLimit + 1)
  binomSeq[0] = 1'i32
  if maxLimit >= 1:
    binomSeq[1] = 1'i32
    for pos in 2 .. maxLimit:
      var doubled = binomSeq[pos - 1] shl 1
      if doubled >= ModValue:
        doubled -= ModValue
      binomSeq[pos] = doubled
  var splitPoint = 1
  while (splitPoint + 1) * (splitPoint + 1) <= maxLimit:
    inc splitPoint
  let maxSmallQ = if splitPoint < maxLimit: splitPoint else: maxLimit
  for smallQ in 2 .. maxSmallQ:
    let upperBound = maxLimit - smallQ
    let prefixEnd = if smallQ - 1 < upperBound: smallQ - 1 else: upperBound
    for pos in 0 .. prefixEnd:
      let val = binomSeq[pos]
      curSeq[pos] = val
      addMod(result[pos + smallQ], val)
    for pos in smallQ .. upperBound:
      var doubled = curSeq[pos - 1] shl 1
      if doubled >= ModValue:
        doubled -= ModValue
      var nextVal = doubled - curSeq[pos - smallQ]
      if nextVal < 0'i32:
        nextVal += ModValue
      curSeq[pos] = nextVal
      addMod(result[pos + smallQ], nextVal)
  let baseQ = splitPoint + 1
  if baseQ <= maxLimit:
    let maxPower = maxLimit div baseQ
    for powerIdx in 1 .. maxPower:
      let baseOffset = powerIdx * baseQ
      let upperBound = maxLimit - baseOffset
      let isOdd = (powerIdx and 1) == 1
      curSeq[0] = binomSeq[0]
      if isOdd:
        addMod(result[baseOffset], curSeq[0])
      else:
        subMod(result[baseOffset], curSeq[0])
      for pos in 1 .. upperBound:
        if powerIdx > 1:
          var doubled = binomSeq[pos - 1] shl 1
          if doubled >= ModValue:
            doubled -= ModValue
          addMod(binomSeq[pos], doubled)
        var totalVal = binomSeq[pos]
        if pos >= powerIdx:
          addMod(totalVal, curSeq[pos - powerIdx])
        curSeq[pos] = totalVal
        if isOdd:
          addMod(result[pos + baseOffset], totalVal)
        else:
          subMod(result[pos + baseOffset], totalVal)

proc solveMain() =
  var queryCount = 0
  if not readInt(queryCount) or queryCount <= 0:
    return
  var queries = newSeq[int32](queryCount)
  var actualCount = 0
  var maxLimit = 0
  for idx in 0 ..< queryCount:
    var queryVal = 0
    if not readInt(queryVal):
      break
    queries[actualCount] = int32(queryVal)
    inc actualCount
    if queryVal > maxLimit:
      maxLimit = queryVal
  if actualCount == 0:
    return
  let answers = computeAnswers(maxLimit)
  for idx in 0 ..< actualCount:
    putCaseLine(int32(idx + 1), answers[int(queries[idx])])
  flushOut()

solveMain()
