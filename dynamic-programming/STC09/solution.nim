{.push checks: off.}
{.passC: "-O3".}

const
  maxN = 2003
  infCost = 1_000_000_000_000_000'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  pref: array[maxN, int64]
  prefBig: array[maxN, int64]
  prevLen: array[maxN, int64]
  dp: array[maxN, array[maxN, int64]]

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

proc appendInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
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

proc solve() =
  var maxLen = 0'i64
  var wordCountRaw = 0'i64
  if not readNextInt64(maxLen):
    return
  if not readNextInt64(wordCountRaw):
    return
  let n = int(wordCountRaw)
  pref[0] = 0'i64
  for i in 1 .. n:
    var w = 0'i64
    discard readNextInt64(w)
    pref[i] = pref[i - 1] + w + 1'i64

  if pref[n] - pref[0] - 1'i64 <= maxLen:
    appendInt64Line(0'i64)
    flushOutput()
    return

  for j in 1 .. n:
    if pref[j] - 1'i64 <= maxLen:
      dp[j][1] = 0'i64
    else:
      break

  var kMin = 1
  for i in 2 .. n:
    let prevBase = pref[i - 1]
    while kMin < i and (prevBase - pref[kMin - 1] - 1'i64) > maxLen:
      inc kMin

    var bestBig = infCost
    for k in kMin ..< i:
      let pLen = prevBase - pref[k - 1] - 1'i64
      prevLen[k] = pLen
      let val = dp[i - 1][k]
      if val < infCost:
        let big = val + pLen
        if big < bestBig:
          bestBig = big
      prefBig[k] = bestBig

    var p = i - 1
    var bestSmall = infCost
    for j in i .. n:
      let curLen = pref[j] - prevBase - 1'i64
      if curLen > maxLen:
        break
      while p >= kMin and prevLen[p] <= curLen:
        let val = dp[i - 1][p]
        if val < infCost:
          let small = val - prevLen[p]
          if small < bestSmall:
            bestSmall = small
        dec p

      var best = infCost
      if bestSmall < infCost:
        let cand = bestSmall + curLen
        if cand < best:
          best = cand
      if p >= kMin:
        let big = prefBig[p]
        if big < infCost:
          let cand = big - curLen
          if cand < best:
            best = cand
      dp[j][i] = best

  var ans = infCost
  let totalBase = pref[n]
  for startIdx in 1 .. n:
    if totalBase - pref[startIdx - 1] - 1'i64 <= maxLen:
      if dp[n][startIdx] < ans:
        ans = dp[n][startIdx]

  appendInt64Line(ans)
  flushOutput()

solve()
