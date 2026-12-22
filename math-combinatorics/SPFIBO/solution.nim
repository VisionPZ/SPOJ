{.push checks: off.}
{.passC: "-O3".}

const MaxFibIndex = 75

var fib: array[MaxFibIndex + 2, int64]
var onesPrefix: array[MaxFibIndex + 2, int64]
var outBuffer = newString(0)

proc initTables() =
  fib[0] = 1'i64
  fib[1] = 1'i64
  onesPrefix[0] = 0'i64
  onesPrefix[1] = 1'i64
  for i in 2 .. MaxFibIndex + 1:
    fib[i] = fib[i - 1] + fib[i - 2]
    onesPrefix[i] = onesPrefix[i - 1] + onesPrefix[i - 2] + fib[i - 1]

proc readAllInput(): string =
  var chunk = newString(1 shl 16)
  var collected = newString(0)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], chunk.len)
    if bytesRead == 0:
      break
    let prevLen = collected.len
    collected.setLen(prevLen + bytesRead)
    copyMem(addr collected[prevLen], addr chunk[0], bytesRead)
  result = collected

proc nextInt64(rawInput: string, cursor: var int): int64 =
  let inputLen = rawInput.len
  while cursor < inputLen and rawInput[cursor] <= ' ':
    inc cursor
  var parsed: int64 = 0
  while cursor < inputLen and rawInput[cursor] >= '0' and rawInput[cursor] <= '9':
    parsed = parsed * 10'i64 + int64(ord(rawInput[cursor]) - ord('0'))
    inc cursor
  result = parsed

proc flushOutput() =
  if outBuffer.len > 0:
    stdout.write(outBuffer)
    outBuffer.setLen(0)

proc writeInt64Line(value: int64) =
  var digits: array[32, char]
  var digitCount = 0
  var current = value
  if current == 0'i64:
    digits[0] = '0'
    digitCount = 1
  else:
    while current > 0'i64:
      let digit = int(current mod 10'i64)
      digits[digitCount] = char(ord('0') + digit)
      inc digitCount
      current = current div 10'i64
  let startLen = outBuffer.len
  outBuffer.setLen(startLen + digitCount + 1)
  for i in 0 ..< digitCount:
    outBuffer[startLen + i] = digits[digitCount - 1 - i]
  outBuffer[startLen + digitCount] = '\n'
  if outBuffer.len >= (1 shl 18):
    flushOutput()

proc countOnesBelow(limitValue: int64): int64 =
  var remaining = limitValue
  var totalOnes: int64 = 0
  for idx in countdown(MaxFibIndex, 1):
    if remaining >= fib[idx]:
      totalOnes = totalOnes + onesPrefix[idx - 1]
      remaining = remaining - fib[idx]
      totalOnes = totalOnes + remaining
  result = totalOnes

proc countPrefixOnes(totalBits: int64): int64 =
  if totalBits <= 0'i64:
    return 0'i64
  var remainingBits = totalBits
  var blockLen = 1
  while blockLen <= MaxFibIndex:
    let blockCount = fib[blockLen - 1]
    let blockBits = int64(blockLen) * blockCount
    if remainingBits <= blockBits:
      break
    remainingBits = remainingBits - blockBits
    inc blockLen
  let fullNumbers = remainingBits div int64(blockLen)
  let partialBits = int(remainingBits mod int64(blockLen))
  let targetNumber = fib[blockLen] + fullNumbers
  var totalOnes = countOnesBelow(targetNumber)
  if partialBits > 0:
    var partialValue = targetNumber
    let stopIndex = blockLen - partialBits + 1
    for idx in countdown(blockLen, stopIndex):
      if partialValue >= fib[idx]:
        totalOnes = totalOnes + 1'i64
        partialValue = partialValue - fib[idx]
  result = totalOnes

proc main() =
  initTables()
  let rawInput = readAllInput()
  var cursor = 0
  let totalBits = nextInt64(rawInput, cursor)
  writeInt64Line(countPrefixOnes(totalBits))
  flushOutput()

main()
