{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 15
  MaxMasks = 1 shl MaxN
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  Unreachable = -1'i64

var
  waiter: array[MaxN, int64]
  prep: array[MaxN, int64]
  dp: array[MaxMasks, int64]
  popc: array[MaxMasks, int]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt64(val: int64) =
  if outputPos + 32 >= OutputBufSize:
    flushOutput()
  var digits: array[24, char]
  var count = 0
  var num = val
  if num == 0'i64:
    digits[0] = '0'
    count = 1
  else:
    while num > 0'i64:
      let q = num div 10'i64
      digits[count] = char(ord('0') + int(num - q * 10'i64))
      inc count
      num = q
  while count > 0:
    dec count
    outputBuf[outputPos] = digits[count]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc sortPrep(count: int) =
  for i in 1 ..< count:
    let key = prep[i]
    var j = i - 1
    while j >= 0 and prep[j] > key:
      prep[j + 1] = prep[j]
      dec j
    prep[j + 1] = key

proc canAchieve(count: int, limitIdle: int64): bool =
  let fullMask = (1 shl count) - 1
  for mask in 1 .. fullMask:
    dp[mask] = Unreachable
  dp[0] = 0'i64

  for mask in 0 ..< fullMask:
    let curArr = dp[mask]
    if curArr < 0'i64:
      continue
    let slot = popc[mask]
    let orderTime = waiter[slot]
    let maxFinish = curArr + limitIdle
    for dish in 0 ..< count:
      let finishTime = orderTime + prep[dish]
      if finishTime > maxFinish:
        break
      let bit = 1 shl dish
      if (mask and bit) != 0:
        continue
      let nextMask = mask or bit
      if nextMask == fullMask:
        return true
      let nextArr = if curArr > finishTime: curArr else: finishTime
      if nextArr > dp[nextMask]:
        dp[nextMask] = nextArr

  result = dp[fullMask] >= 0'i64

proc solve() =
  var rawN = 0'i64
  if not readNextInt(rawN):
    return
  let n = int(rawN)
  for i in 0 ..< n:
    discard readNextInt(waiter[i])
  for i in 0 ..< n:
    discard readNextInt(prep[i])

  sortPrep(n)

  let fullMask = (1 shl n) - 1
  for mask in 1 .. fullMask:
    popc[mask] = popc[mask shr 1] + (mask and 1)

  var lo = waiter[0] + prep[0]
  var hi = waiter[n - 1] + prep[n - 1]
  while lo < hi:
    let mid = lo + ((hi - lo) shr 1)
    if canAchieve(n, mid):
      hi = mid
    else:
      lo = mid + 1'i64

  appendInt64(lo)
  flushOutput()

solve()
