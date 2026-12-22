{.push checks: off.}
{.passC: "-O3".}

const inputBlockBytes = 1 shl 20
const flushBlockBytes = 1 shl 18
const maxArraySize = 100005
const firstDigitValue = 48
const dashByte = 45
const lastDigitByte = 57
const maxSpaceByte = 32
const charA = 97
const charM = 109
const charR = 114
const cmdAdd = 1
const cmdMinus = 2
const cmdAddIn = 3
const cmdMinusIn = 4
const cmdReset = 5
const cmdFind = 6

var inputBuffer: array[inputBlockBytes, char]
var inputPos = 0
var inputLen = 0
var inputDone = false

var outputBuffer: array[flushBlockBytes + 64, char]
var outputLen = 0

var fenwick: array[maxArraySize + 4, int64]
var pointOffset: array[maxArraySize + 4, int64]
var digitStack: array[24, char]

proc refillInput(): bool {.inline.} =
  if inputDone:
    return false
  inputLen = stdin.readBuffer(addr inputBuffer[0], inputBlockBytes)
  inputPos = 0
  if inputLen <= 0:
    inputDone = true
    return false
  return true

proc nextByte(): int {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return -1
  result = int(uint8(inputBuffer[inputPos]))
  inc(inputPos)

proc nextInt64(): int64 {.inline.} =
  var byteVal = nextByte()
  while byteVal >= 0 and byteVal <= maxSpaceByte:
    byteVal = nextByte()
  if byteVal < 0:
    return 0
  var isNegative = false
  if byteVal == dashByte:
    isNegative = true
    byteVal = nextByte()
  var parsedValue = 0'i64
  while byteVal >= firstDigitValue and byteVal <= lastDigitByte:
    parsedValue = parsedValue * 10'i64 + int64(byteVal - firstDigitValue)
    byteVal = nextByte()
  if isNegative:
    return -parsedValue
  return parsedValue

proc nextCommand(): int {.inline.} =
  var byteVal = nextByte()
  while byteVal >= 0 and byteVal <= maxSpaceByte:
    byteVal = nextByte()
  if byteVal < 0:
    return 0
  let firstChar = byteVal
  var tokenLength = 1
  byteVal = nextByte()
  while byteVal > maxSpaceByte:
    inc(tokenLength)
    byteVal = nextByte()
  if firstChar == charA:
    if tokenLength == 3:
      return cmdAdd
    return cmdAddIn
  if firstChar == charM:
    if tokenLength == 5:
      return cmdMinus
    return cmdMinusIn
  if firstChar == charR:
    return cmdReset
  return cmdFind

proc flushOutput() {.inline.} =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLen)
    outputLen = 0

proc appendChar(ch: char) {.inline.} =
  outputBuffer[outputLen] = ch
  inc(outputLen)

proc appendCaseHeader(caseNumber: int) {.inline.} =
  if caseNumber > 1:
    appendChar('\n')
  appendChar('C')
  appendChar('a')
  appendChar('s')
  appendChar('e')
  appendChar(' ')
  appendChar('#')
  var remaining = caseNumber
  var digitCount = 0
  while remaining > 0:
    digitStack[digitCount] = char(firstDigitValue + (remaining mod 10))
    remaining = remaining div 10
    inc(digitCount)
  while digitCount > 0:
    dec(digitCount)
    appendChar(digitStack[digitCount])
  appendChar('\n')
  if outputLen >= flushBlockBytes:
    flushOutput()

proc appendInt64Line(value: int64) {.inline.} =
  var magnitude: uint64
  if value < 0:
    appendChar('-')
    magnitude = 0'u64 - cast[uint64](value)
  else:
    magnitude = uint64(value)
  if magnitude == 0'u64:
    appendChar('0')
  else:
    var digitCount = 0
    while magnitude > 0'u64:
      digitStack[digitCount] = char(firstDigitValue + int(magnitude mod 10'u64))
      magnitude = magnitude div 10'u64
      inc(digitCount)
    while digitCount > 0:
      dec(digitCount)
      appendChar(digitStack[digitCount])
  appendChar('\n')
  if outputLen >= flushBlockBytes:
    flushOutput()

proc fenwickAdd(index: int, delta: int64, limitSize: int) {.inline.} =
  var pos = index
  while pos <= limitSize:
    fenwick[pos] = fenwick[pos] + delta
    pos = pos + (pos and (-pos))

proc fenwickSum(index: int): int64 {.inline.} =
  var pos = index
  var total = 0'i64
  while pos > 0:
    total = total + fenwick[pos]
    pos = pos - (pos and (-pos))
  return total

proc solve() =
  let caseCount = int(nextInt64())
  for caseNumber in 1 .. caseCount:
    let arraySize = int(nextInt64())
    let queryCount = int(nextInt64())
    let initialValue = nextInt64()
    let clearBytes = (arraySize + 2) * sizeof(int64)
    zeroMem(addr fenwick[0], clearBytes)
    zeroMem(addr pointOffset[0], clearBytes)
    appendCaseHeader(caseNumber)
    for _ in 0 ..< queryCount:
      let cmdCode = nextCommand()
      case cmdCode
      of cmdAdd:
        let leftIdx = int(nextInt64())
        let rightIdx = int(nextInt64())
        let delta = nextInt64()
        fenwickAdd(leftIdx, delta, arraySize)
        if rightIdx < arraySize:
          fenwickAdd(rightIdx + 1, -delta, arraySize)
      of cmdMinus:
        let leftIdx = int(nextInt64())
        let rightIdx = int(nextInt64())
        let delta = nextInt64()
        fenwickAdd(leftIdx, -delta, arraySize)
        if rightIdx < arraySize:
          fenwickAdd(rightIdx + 1, delta, arraySize)
      of cmdAddIn:
        let targetIdx = int(nextInt64())
        let delta = nextInt64()
        pointOffset[targetIdx] = pointOffset[targetIdx] + delta
      of cmdMinusIn:
        let targetIdx = int(nextInt64())
        let delta = nextInt64()
        pointOffset[targetIdx] = pointOffset[targetIdx] - delta
      of cmdReset:
        let targetIdx = int(nextInt64())
        let newValue = nextInt64()
        let prefixValue = fenwickSum(targetIdx)
        pointOffset[targetIdx] = newValue - initialValue - prefixValue
      of cmdFind:
        let targetIdx = int(nextInt64())
        let currentValue = initialValue + fenwickSum(targetIdx) + pointOffset[targetIdx]
        appendInt64Line(currentValue)
      else:
        discard
  flushOutput()

solve()
