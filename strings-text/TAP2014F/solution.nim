{.push checks: off.}
{.passC: "-O3".}

const
  maxStrings = 100
  maxSeasons = 10000
  alphabetSize = 26
  pruneCap = maxSeasons + 1
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 16
  firstDigitCode = 48
  firstLetterCode = 97

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  charCodes: array[maxStrings, uint8]
  tempOrder: array[maxStrings, uint8]
  letterCounts: array[alphabetSize, int32]
  rankCounts: array[maxStrings, int32]
  orderStack: array[maxSeasons + 1, array[maxStrings, uint8]]
  rankStack: array[maxSeasons + 1, array[maxStrings, uint8]]
  maxRankStack: array[maxSeasons + 1, uint8]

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

proc readClampedInt(parsed: var int, limitValue: int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    let digit = ord(ch) - firstDigitCode
    if acc < limitValue:
      acc = acc * 10 + digit
      if acc > limitValue:
        acc = limitValue
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readFertilizerChars(count: int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  for idx in 0 ..< count:
    if idx > 0:
      if not nextByte(ch):
        return false
    charCodes[idx] = uint8(ord(ch) - firstLetterCode)
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  if rem == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc advanceDepth(prevLen: int, stringCount: int) =
  let nextLen = prevLen + 1
  if maxRankStack[prevLen] == uint8(stringCount - 1):
    for pos in 0 ..< stringCount:
      orderStack[nextLen][pos] = orderStack[prevLen][pos]
      rankStack[nextLen][pos] = rankStack[prevLen][pos]
    maxRankStack[nextLen] = maxRankStack[prevLen]
    return
  for letter in 0 ..< alphabetSize:
    letterCounts[letter] = 0
  for pos in 0 ..< stringCount:
    let stringId = int(orderStack[prevLen][pos])
    inc letterCounts[int(charCodes[stringId])]
  var runningStart = 0'i32
  for letter in 0 ..< alphabetSize:
    let bucketSize = letterCounts[letter]
    letterCounts[letter] = runningStart
    runningStart += bucketSize
  for pos in 0 ..< stringCount:
    let stringId = int(orderStack[prevLen][pos])
    let letter = int(charCodes[stringId])
    let dest = int(letterCounts[letter])
    tempOrder[dest] = uint8(stringId)
    inc letterCounts[letter]
  let rankLimit = int(maxRankStack[prevLen]) + 1
  for rankVal in 0 ..< rankLimit:
    rankCounts[rankVal] = 0
  for pos in 0 ..< stringCount:
    let stringId = int(tempOrder[pos])
    inc rankCounts[int(rankStack[prevLen][stringId])]
  runningStart = 0'i32
  for rankVal in 0 ..< rankLimit:
    let bucketSize = rankCounts[rankVal]
    rankCounts[rankVal] = runningStart
    runningStart += bucketSize
  for pos in 0 ..< stringCount:
    let stringId = int(tempOrder[pos])
    let rankVal = int(rankStack[prevLen][stringId])
    let dest = int(rankCounts[rankVal])
    orderStack[nextLen][dest] = uint8(stringId)
    inc rankCounts[rankVal]
  var nextMaxRank = 0
  let firstId = int(orderStack[nextLen][0])
  rankStack[nextLen][firstId] = 0'u8
  for pos in 1 ..< stringCount:
    let prevId = int(orderStack[nextLen][pos - 1])
    let curId = int(orderStack[nextLen][pos])
    if rankStack[prevLen][curId] != rankStack[prevLen][prevId] or
        charCodes[curId] != charCodes[prevId]:
      inc nextMaxRank
    rankStack[nextLen][curId] = uint8(nextMaxRank)
  maxRankStack[nextLen] = uint8(nextMaxRank)

proc main() =
  var stringCount = 0
  var seasonCount = 0
  if not readClampedInt(stringCount, maxStrings):
    return
  if not readClampedInt(seasonCount, maxSeasons):
    return
  for stringId in 0 ..< stringCount:
    orderStack[0][stringId] = uint8(stringId)
    rankStack[0][stringId] = 0'u8
  maxRankStack[0] = 0'u8
  var currentLen = 0
  for seasonIdx in 0 ..< seasonCount:
    var pruneCount = 0
    var queryPos = 0
    if not readClampedInt(pruneCount, pruneCap):
      break
    if not readFertilizerChars(stringCount):
      break
    if not readClampedInt(queryPos, maxStrings):
      break
    if pruneCount >= currentLen:
      currentLen = 0
    else:
      currentLen -= pruneCount
    advanceDepth(currentLen, stringCount)
    inc currentLen
    writeIntLine(int(orderStack[currentLen][queryPos - 1]) + 1)
  flushOutput()

main()
