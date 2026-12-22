{.push checks: off.}
{.passC: "-O3".}

const maxHalfLength = 1000
const halfTableEntries = 250_500
const modulus: int64 = 1_000_000_007
const initialInputBytes = 1 shl 20
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const digitBufferSize = 12

const twoDigitPairs = (
  "00010203040506070809" &
  "10111213141516171819" &
  "20212223242526272829" &
  "30313233343536373839" &
  "40414243444546474849" &
  "50515253545556575859" &
  "60616263646566676869" &
  "70717273747576777879" &
  "80818283848586878889" &
  "90919293949596979899"
)

var factorial: array[maxHalfLength + 1, int64]
var invFactorial: array[maxHalfLength + 1, int64]
var invNumber: array[maxHalfLength + 1, int64]
var rowStart: array[maxHalfLength + 1, int32]
var narayanaTable: array[halfTableEntries, int32]

proc modPower(baseValue: int64, exponentValue: int64): int64 =
  var factor = baseValue mod modulus
  var power = exponentValue
  var accumulator: int64 = 1
  while power > 0:
    if (power and 1) != 0:
      accumulator = (accumulator * factor) mod modulus
    factor = (factor * factor) mod modulus
    power = power shr 1
  result = accumulator

proc buildNarayanaTable() =
  factorial[0] = 1
  for value in 1 .. maxHalfLength:
    factorial[value] = (factorial[value - 1] * int64(value)) mod modulus
  invFactorial[maxHalfLength] = modPower(factorial[maxHalfLength], modulus - 2)
  for value in countdown(maxHalfLength, 1):
    invFactorial[value - 1] = (invFactorial[value] * int64(value)) mod modulus
  for value in 1 .. maxHalfLength:
    invNumber[value] = (invFactorial[value] * factorial[value - 1]) mod modulus
  var cursor = 0
  for stepCount in 1 .. maxHalfLength:
    rowStart[stepCount] = int32(cursor)
    let halfCount = (stepCount + 1) shr 1
    let stepFact = factorial[stepCount]
    let stepFactSq = (stepFact * stepFact) mod modulus
    let rowFactor = (stepFactSq * invNumber[stepCount]) mod modulus
    for peakCount in 1 .. halfCount:
      let remaining = stepCount - peakCount
      let invFirst = (invFactorial[peakCount] * invFactorial[remaining]) mod modulus
      let invSecond = (invFactorial[peakCount - 1] * invFactorial[remaining + 1]) mod modulus
      let partial = (rowFactor * invFirst) mod modulus
      narayanaTable[cursor + peakCount - 1] = int32((partial * invSecond) mod modulus)
    cursor += halfCount

proc lookupNarayana(stepCount: int, peakCount: int): int32 {.inline.} =
  let mirrorPeak = stepCount + 1 - peakCount
  let foldedPeak = if peakCount <= mirrorPeak: peakCount else: mirrorPeak
  result = narayanaTable[rowStart[stepCount] + foldedPeak - 1]

proc readAllInput(): string =
  var inputData = newStringOfCap(initialInputBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool {.inline.} =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc appendInt(outputBuffer: var string, value: int32) {.inline.} =
  var digits: array[digitBufferSize, char]
  var writePos = digitBufferSize
  var remaining = value
  while remaining >= 100:
    let pairIndex = int(remaining mod 100) shl 1
    remaining = remaining div 100
    writePos -= 2
    digits[writePos] = twoDigitPairs[pairIndex]
    digits[writePos + 1] = twoDigitPairs[pairIndex + 1]
  if remaining >= 10:
    let pairIndex = int(remaining) shl 1
    writePos -= 2
    digits[writePos] = twoDigitPairs[pairIndex]
    digits[writePos + 1] = twoDigitPairs[pairIndex + 1]
  else:
    dec writePos
    digits[writePos] = char(firstDigitValue + int(remaining))
  let digitCount = digitBufferSize - writePos
  let prevLength = outputBuffer.len
  outputBuffer.setLen(prevLength + digitCount)
  copyMem(addr(outputBuffer[prevLength]), addr(digits[writePos]), digitCount)

proc main() =
  buildNarayanaTable()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var stepCount = 0
  var peakCount = 0
  for caseIndex in 0 ..< caseCount:
    if not readNextInt(inputData, scanPos, stepCount):
      break
    if not readNextInt(inputData, scanPos, peakCount):
      break
    let answer = lookupNarayana(stepCount, peakCount)
    appendInt(outputBuffer, answer)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
