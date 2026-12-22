{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 16
  outputBufSize = 1 shl 18
  firstDigitCode = 48
  maxMultiplier = 9
  maxPeriodLen = 89
  impossibleLine = "Impossible\n"
  impossibleLen = 11

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  cycleBuf: array[maxPeriodLen, char]

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc readNextInt(): int {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  result = value

proc powTenMod(exponent: int; modulus: int): int {.inline.} =
  var acc = 1
  var base = 10 mod modulus
  var remExp = exponent
  while remExp > 0:
    if (remExp and 1) != 0:
      acc = (acc * base) mod modulus
    base = (base * base) mod modulus
    remExp = remExp shr 1
  result = acc

proc findLastDigit(digitCount: int; multiplier: int; denominator: int): int {.inline.} =
  let powMod = powTenMod(digitCount, denominator)
  let diffMod = (powMod + denominator - 1) mod denominator
  for candidate in multiplier .. maxMultiplier:
    if (candidate * diffMod) mod denominator == 0:
      return candidate
  result = -1

proc buildCycle(lastDigit: int; denominator: int): int {.inline.} =
  var remainder = lastDigit
  var periodLen = 0
  while true:
    let scaled = remainder * 10
    cycleBuf[periodLen] = char(firstDigitCode + (scaled div denominator))
    remainder = scaled mod denominator
    inc periodLen
    if remainder == lastDigit:
      break
  result = periodLen

proc emitImpossible() {.inline.} =
  if outputPos + impossibleLen > outputBufSize:
    flushOutput()
  for idx in 0 ..< impossibleLen:
    outputBuf[outputPos + idx] = impossibleLine[idx]
  outputPos += impossibleLen

proc emitRepeatedCycle(digitCount: int; periodLen: int) =
  if digitCount + 1 > outputBufSize - outputPos:
    flushOutput()
  if digitCount + 1 <= outputBufSize:
    let basePos = outputPos
    copyMem(addr outputBuf[basePos], addr cycleBuf[0], periodLen)
    var copied = periodLen
    while copied < digitCount:
      let copySize = min(copied, digitCount - copied)
      copyMem(addr outputBuf[basePos + copied], addr outputBuf[basePos], copySize)
      copied += copySize
    outputBuf[basePos + digitCount] = '\n'
    outputPos = basePos + digitCount + 1
  else:
    let blockCap = (outputBufSize div periodLen) * periodLen
    copyMem(addr outputBuf[0], addr cycleBuf[0], periodLen)
    var copied = periodLen
    while copied < blockCap:
      let copySize = min(copied, blockCap - copied)
      copyMem(addr outputBuf[copied], addr outputBuf[0], copySize)
      copied += copySize
    var remaining = digitCount
    while remaining >= blockCap:
      discard writeBuffer(stdout, addr outputBuf[0], blockCap)
      remaining -= blockCap
    outputPos = remaining
    outputBuf[outputPos] = '\n'
    inc outputPos

proc solveCase(digitCount: int; multiplier: int) {.inline.} =
  let denominator = 10 * multiplier - 1
  let lastDigit = findLastDigit(digitCount, multiplier, denominator)
  if lastDigit < 0:
    emitImpossible()
    return
  let periodLen = buildCycle(lastDigit, denominator)
  emitRepeatedCycle(digitCount, periodLen)

proc main() =
  let caseCount = readNextInt()
  for caseIdx in 0 ..< caseCount:
    let digitCount = readNextInt()
    let multiplier = readNextInt()
    solveCase(digitCount, multiplier)
  flushOutput()

main()
