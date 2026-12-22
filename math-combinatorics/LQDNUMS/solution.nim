{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  maxTableDigits = 18

var
  powersOfTen: array[maxTableDigits + 1, int64]
  blockEndLengths: array[maxTableDigits + 1, int64]

proc initTables() =
  powersOfTen[0] = 1'i64
  for digitPos in 1..maxTableDigits:
    powersOfTen[digitPos] = powersOfTen[digitPos - 1] * 10'i64
  blockEndLengths[0] = 0'i64
  blockEndLengths[1] = 9'i64
  for digitCount in 2..maxTableDigits - 1:
    blockEndLengths[digitCount] = (9'i64 * int64(digitCount) - 1'i64) * powersOfTen[digitCount - 1] + 1'i64

proc compressedLength(upperValue: int64): int64 =
  if upperValue < 10'i64:
    return upperValue
  var digitCount = 1
  while digitCount < maxTableDigits - 1 and upperValue >= powersOfTen[digitCount]:
    inc(digitCount)
  let blockStart = powersOfTen[digitCount - 1]
  let totalBlockDigits = (upperValue - blockStart + 1'i64) * int64(digitCount)
  let firstDigit = upperValue div blockStart
  let middleDigits = (upperValue mod blockStart) div 10'i64
  let lastDigit = upperValue mod 10'i64
  let neededLastDigit = (firstDigit + 1'i64) mod 10'i64
  var boundaryPairs = (firstDigit - 1'i64) * powersOfTen[digitCount - 2] + middleDigits
  if lastDigit >= neededLastDigit:
    inc(boundaryPairs)
  var internalPairs = 0'i64
  for leftPos in 0..digitCount - 2:
    let suffixPow = powersOfTen[digitCount - 2 - leftPos]
    let suffixValue = upperValue mod suffixPow
    let pairValue = (upperValue div suffixPow) mod 100'i64
    let leftDigit = pairValue div 10'i64
    let rightDigit = pairValue mod 10'i64
    if leftPos == 0:
      internalPairs += (leftDigit - 1'i64) * suffixPow
    else:
      let prefixValue = upperValue div (suffixPow * 100'i64)
      let minPrefix = powersOfTen[leftPos - 1]
      internalPairs += (prefixValue - minPrefix) * 10'i64 * suffixPow + leftDigit * suffixPow
    if rightDigit > leftDigit:
      internalPairs += suffixPow
    elif rightDigit == leftDigit:
      internalPairs += suffixValue + 1'i64
  result = blockEndLengths[digitCount - 1] + totalBlockDigits - boundaryPairs - internalPairs

proc solveTargetLength(targetLength: int64): int64 =
  if targetLength <= 9'i64:
    return targetLength
  var digitCount = 2
  while digitCount < maxTableDigits - 1 and blockEndLengths[digitCount] < targetLength:
    inc(digitCount)
  var lowValue = powersOfTen[digitCount - 1]
  var highValue = powersOfTen[digitCount] - 1'i64
  while lowValue < highValue:
    let midValue = lowValue + (highValue - lowValue + 1'i64) div 2'i64
    if compressedLength(midValue) <= targetLength:
      lowValue = midValue
    else:
      highValue = midValue - 1'i64
  result = lowValue

proc readNextInt64(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc(scanPos)
  if scanPos >= dataLen:
    return false
  var accumulator = 0'i64
  while scanPos < dataLen:
    let charCode = ord(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    accumulator = accumulator * 10'i64 + int64(charCode - firstDigitCode)
    inc(scanPos)
  parsedValue = accumulator
  return true

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  initTables()
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  var scanPos = 0
  var targetLength = 0'i64
  var outputBuffer = ""
  while readNextInt64(inputData, scanPos, targetLength):
    outputBuffer.add($solveTargetLength(targetLength))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)

main()
