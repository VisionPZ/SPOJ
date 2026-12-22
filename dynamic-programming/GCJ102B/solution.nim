{.push checks: off.}
{.passC: "-O3".}

const
  maxRounds = 10
  maxTeams = 1 shl maxRounds
  maxStates = maxRounds + 1
  infCost = 1_000_000_000_000_000'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  casePrefix = "Case #"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  missLimit: array[maxTeams, int]
  dp: array[2, array[maxTeams, array[maxStates, int64]]]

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

proc appendInt64(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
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

proc writeCaseLine(caseIndex: int; answer: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< casePrefix.len:
    outputBuf[outputPos] = casePrefix[idx]
    inc outputPos
  appendInt64(int64(caseIndex))
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt64(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveCase(): int64 =
  var roundCountRaw = 0'i64
  discard readNextInt64(roundCountRaw)
  let roundCount = int(roundCountRaw)
  let teamCount = 1 shl roundCount
  for teamIdx in 0 ..< teamCount:
    var limitRaw = 0'i64
    discard readNextInt64(limitRaw)
    missLimit[teamIdx] = int(limitRaw)

  var curSlot = 0
  for teamIdx in 0 ..< teamCount:
    let allowed = missLimit[teamIdx]
    for missedAbove in 0 .. roundCount:
      if missedAbove <= allowed:
        dp[curSlot][teamIdx][missedAbove] = 0'i64
      else:
        dp[curSlot][teamIdx][missedAbove] = infCost

  var matchCount = teamCount
  for roundIdx in 1 .. roundCount:
    matchCount = matchCount shr 1
    let maxMissedAbove = roundCount - roundIdx
    let nxtSlot = curSlot xor 1
    for matchIdx in 0 ..< matchCount:
      var price = 0'i64
      discard readNextInt64(price)
      let leftIdx = matchIdx shl 1
      let rightIdx = leftIdx or 1
      for missedAbove in 0 .. maxMissedAbove:
        var buyCost = price + dp[curSlot][leftIdx][missedAbove] + dp[curSlot][rightIdx][missedAbove]
        if buyCost > infCost:
          buyCost = infCost
        var skipCost = dp[curSlot][leftIdx][missedAbove + 1] + dp[curSlot][rightIdx][missedAbove + 1]
        if skipCost > infCost:
          skipCost = infCost
        if buyCost < skipCost:
          dp[nxtSlot][matchIdx][missedAbove] = buyCost
        else:
          dp[nxtSlot][matchIdx][missedAbove] = skipCost
    curSlot = nxtSlot

  return dp[curSlot][0][0]

proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for caseIdx in 1 .. caseCount:
    let answer = solveCase()
    writeCaseLine(caseIdx, answer)
  flushOutput()

main()
