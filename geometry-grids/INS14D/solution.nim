{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 20
  outputBufSize = 1 shl 18
  outputGuardBytes = 24
  maxDigits = 20
  firstDigitCode = 48
  digitPairs = "00010203040506070809101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize + outputGuardBytes, char]
  outputPos: int

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc readNextInt(): int {.inline.} =
  var currentChar = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return -1
    currentChar = inputBuf[inputPos]
    inc inputPos
    if currentChar > ' ':
      break
  if currentChar < '0' or currentChar > '9':
    return -1
  var value = 0
  while currentChar >= '0' and currentChar <= '9':
    value = value * 10 + (ord(currentChar) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    currentChar = inputBuf[inputPos]
    inc inputPos
  result = value

proc writeIntLine(value: int) {.inline.} =
  if outputPos >= outputBufSize:
    flushOutput()
  if value < 10:
    outputBuf[outputPos] = chr(firstDigitCode + value)
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var digitScratch: array[maxDigits, char]
  var remaining = value
  var writeIdx = maxDigits
  while remaining >= 100:
    let pairOffset = (remaining mod 100) shl 1
    remaining = remaining div 100
    writeIdx -= 2
    digitScratch[writeIdx] = digitPairs[pairOffset]
    digitScratch[writeIdx + 1] = digitPairs[pairOffset + 1]
  if remaining >= 10:
    let pairOffset = remaining shl 1
    writeIdx -= 2
    digitScratch[writeIdx] = digitPairs[pairOffset]
    digitScratch[writeIdx + 1] = digitPairs[pairOffset + 1]
  else:
    dec writeIdx
    digitScratch[writeIdx] = chr(firstDigitCode + remaining)
  let digitLen = maxDigits - writeIdx
  copyMem(addr outputBuf[outputPos], addr digitScratch[writeIdx], digitLen)
  outputPos += digitLen
  outputBuf[outputPos] = '\n'
  inc outputPos

proc main() =
  let caseCount = readNextInt()
  for caseIdx in 0 ..< caseCount:
    let wallCount = readNextInt()
    if wallCount < 0:
      break
    writeIntLine(wallCount div 3)
  flushOutput()

main()
