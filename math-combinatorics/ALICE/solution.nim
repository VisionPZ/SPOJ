{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  maxDigits = 20

type
  FastReader = object
    buffer: array[readChunkSize, char]
    position: int
    loaded: int

proc readNextByte(reader: var FastReader): int {.inline.} =
  if reader.position >= reader.loaded:
    reader.loaded = readBuffer(stdin, addr reader.buffer[0], readChunkSize)
    reader.position = 0
    if reader.loaded == 0:
      return -1
  result = ord(reader.buffer[reader.position])
  inc reader.position

proc readNextInt(reader: var FastReader): int {.inline.} =
  var byteVal = readNextByte(reader)
  while byteVal >= 0 and byteVal <= 32:
    byteVal = readNextByte(reader)
  if byteVal < 0:
    return 0
  var isNegative = false
  if byteVal == ord('-'):
    isNegative = true
    byteVal = readNextByte(reader)
  var value = 0
  while byteVal >= firstDigitCode and byteVal <= firstDigitCode + 9:
    value = value * 10 + (byteVal - firstDigitCode)
    byteVal = readNextByte(reader)
  if isNegative:
    result = -value
  else:
    result = value

proc appendPositiveInt(target: var string; number: int) {.inline.} =
  var digits: array[maxDigits, char]
  var remaining = number
  var digitCount = 0
  while remaining > 0:
    let nextValue = remaining div 10
    digits[digitCount] = char(firstDigitCode + (remaining - nextValue * 10))
    remaining = nextValue
    inc digitCount
  if digitCount == 0:
    target.add('0')
    return
  for index in countdown(digitCount - 1, 0):
    target.add(digits[index])

proc aliceWins(onesCount, largeCount, largeSum: int): bool {.inline.} =
  let restScore = if largeCount == 0: 0 else: largeSum + largeCount - 1
  if restScore == 0 or restScore == 2:
    result = (onesCount mod 3) != 0
  else:
    result = ((onesCount and 1) != 0) or ((restScore and 1) != 0)

proc main() =
  var reader: FastReader
  let caseCount = readNextInt(reader)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1 .. caseCount:
    let itemCount = readNextInt(reader)
    var onesCount = 0
    var largeCount = 0
    var largeSum = 0
    for itemIndex in 0 ..< itemCount:
      let value = readNextInt(reader)
      if value == 1:
        inc onesCount
      else:
        inc largeCount
        largeSum += value
    outputBuffer.add("Case #")
    appendPositiveInt(outputBuffer, caseIndex)
    if aliceWins(onesCount, largeCount, largeSum):
      outputBuffer.add(": Alice\n")
    else:
      outputBuffer.add(": Bob\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
