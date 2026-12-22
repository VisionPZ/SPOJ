{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxBitIndex = 31
const fullWordValues: uint64 = 1'u64 shl 32
const fullWordOnes: uint64 = 32'u64 shl 31

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  var isNegative = false
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    let digit = ord(ch) - firstDigitValue
    if digit >= 0 and digit <= 9:
      break
    if ch == '-':
      isNegative = true
      scanPos += 1
      break
    if ch == '+':
      scanPos += 1
      break
    scanPos += 1
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    scanPos += 1
  if isNegative:
    result = -value
  else:
    result = value

proc countOnesUpTo(limitVal: uint64): uint64 =
  let totalCount = limitVal + 1'u64
  var bitSum: uint64 = 0'u64
  for bitIndex in 0 .. maxBitIndex:
    let halfPeriod = 1'u64 shl bitIndex
    let periodMask = (halfPeriod shl 1) - 1'u64
    let fullCycles = totalCount shr (bitIndex + 1)
    let remainder = totalCount and periodMask
    bitSum += fullCycles shl bitIndex
    if remainder > halfPeriod:
      bitSum += remainder - halfPeriod
  result = bitSum

proc countOnesNonNeg(lowVal: uint64, highVal: uint64): uint64 =
  let highSum = countOnesUpTo(highVal)
  if lowVal == 0'u64:
    result = highSum
  else:
    result = highSum - countOnesUpTo(lowVal - 1'u64)

proc countOnesInRange(lowVal: int64, highVal: int64): uint64 =
  if lowVal >= 0:
    result = countOnesNonNeg(uint64(lowVal), uint64(highVal))
  elif highVal < 0:
    let unsignedLow = uint64(lowVal + int64(fullWordValues))
    let unsignedHigh = uint64(highVal + int64(fullWordValues))
    result = countOnesNonNeg(unsignedLow, unsignedHigh)
  else:
    let unsignedLow = uint64(lowVal + int64(fullWordValues))
    let negativeOnes = fullWordOnes - countOnesUpTo(unsignedLow - 1'u64)
    result = negativeOnes + countOnesUpTo(uint64(highVal))

proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for caseIndex in 0 ..< caseCount:
    let lowVal = nextInt64(inputData, scanPos)
    let highVal = nextInt64(inputData, scanPos)
    let answer = countOnesInRange(lowVal, highVal)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
