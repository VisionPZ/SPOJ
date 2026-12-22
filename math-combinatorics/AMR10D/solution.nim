{.push checks: off.}
{.passC: "-O3".}

const
  ChunkSize = 65536
  FlushLimit = 1 shl 18
  Sentinel = 1000000

var
  inputBuf: string
  inputPos: int
  outputBuf: string

proc loadInput() =
  var chunk: array[ChunkSize, char]
  while true:
    let got = readBuffer(stdin, addr chunk[0], ChunkSize)
    if got <= 0:
      break
    let prevLen = inputBuf.len
    inputBuf.setLen(prevLen + got)
    copyMem(addr inputBuf[prevLen], addr chunk[0], got)

proc nextInt(): int =
  while inputPos < inputBuf.len and inputBuf[inputPos] <= ' ':
    inc inputPos
  var value = 0
  while inputPos < inputBuf.len and inputBuf[inputPos] >= '0' and inputBuf[inputPos] <= '9':
    value = value * 10 + (ord(inputBuf[inputPos]) - ord('0'))
    inc inputPos
  value

proc flushOutput() =
  if outputBuf.len > 0:
    discard writeBuffer(stdout, unsafeAddr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendInt(value: int) =
  var rem = value
  if rem < 0:
    outputBuf.add('-')
    rem = -rem
  var digits: array[16, char]
  var count = 0
  if rem == 0:
    outputBuf.add('0')
    return
  while rem > 0:
    digits[count] = char(ord('0') + (rem mod 10))
    rem = rem div 10
    inc count
  for i in countdown(count - 1, 0):
    outputBuf.add(digits[i])

proc solveCase(counts: array[10, int]): int =
  var totalCount = 0
  var totalSum = 0
  for digit in 1..9:
    totalCount += counts[digit]
    totalSum += digit * counts[digit]
  let targetRem = (totalSum * 6) mod 11
  var lowBits: array[11, uint64]
  var highBits: array[11, uint64]
  lowBits[0] = 1'u64
  for digit in 1..9:
    for copyIdx in 0..<counts[digit]:
      var nextLow = lowBits
      var nextHigh = highBits
      for rem in 0..10:
        let prevLow = lowBits[rem]
        let prevHigh = highBits[rem]
        if prevLow != 0'u64 or prevHigh != 0'u64:
          let sumRem = rem + digit
          let nextRem = if sumRem >= 11: sumRem - 11 else: sumRem
          nextLow[nextRem] = nextLow[nextRem] or (prevLow shl 1)
          nextHigh[nextRem] = nextHigh[nextRem] or (prevHigh shl 1) or (prevLow shr 63)
      lowBits = nextLow
      highBits = nextHigh
  let targetLow = lowBits[targetRem]
  let targetHigh = highBits[targetRem]
  var bestLen = Sentinel
  for posCount in 0..totalCount:
    let reachable =
      if posCount < 64:
        ((targetLow shr posCount) and 1'u64) != 0'u64
      else:
        ((targetHigh shr (posCount - 64)) and 1'u64) != 0'u64
    if reachable:
      let negCount = totalCount - posCount
      let larger = if posCount >= negCount: posCount else: negCount
      let smaller = totalCount - larger
      let oddLen = larger * 2 - 1
      let evenLen = smaller * 2
      let candidate = if oddLen > evenLen: oddLen else: evenLen
      if candidate < bestLen:
        bestLen = candidate
  if bestLen == Sentinel:
    return -1
  bestLen

proc main() =
  loadInput()
  outputBuf = newStringOfCap(FlushLimit + 4096)
  let testCount = nextInt()
  for caseIdx in 0..<testCount:
    var counts: array[10, int]
    for digit in 1..9:
      counts[digit] = nextInt()
    appendInt(solveCase(counts))
    outputBuf.add('\n')
    if outputBuf.len >= FlushLimit:
      flushOutput()
  flushOutput()

main()
