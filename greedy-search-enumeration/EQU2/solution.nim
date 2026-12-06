{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const limbBase = 1000000000'i64
const limbDigits = 9
const zeroCharCode = 48
const cacheLimit = 1000

type BigUint = seq[int32]

proc readInputBuffer(): string =
  result = newStringOfCap(readChunkBytes)
  var chunkBuffer: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunkBuffer[0], bytesRead)

proc readNextInt(data: string, pos: var int, parsedOut: var int64): bool =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    return false
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - zeroCharCode)
    pos += 1
  parsedOut = value
  return true

proc toBigUint(initialValue: int64): BigUint =
  if initialValue <= 0'i64:
    return @[0'i32]
  result = @[]
  var remaining = initialValue
  while remaining > 0'i64:
    result.add int32(remaining mod limbBase)
    remaining = remaining div limbBase

proc multiplyAdd(termFactor: int64, currentValue: BigUint, previousValue: BigUint): BigUint =
  let maxLimbs = max(currentValue.len, previousValue.len)
  result = newSeq[int32](maxLimbs)
  var carry = 0'i64
  for limbIndex in 0 ..< maxLimbs:
    var total = carry
    if limbIndex < currentValue.len:
      total += termFactor * int64(currentValue[limbIndex])
    if limbIndex < previousValue.len:
      total += int64(previousValue[limbIndex])
    result[limbIndex] = int32(total mod limbBase)
    carry = total div limbBase
  while carry > 0'i64:
    result.add int32(carry mod limbBase)
    carry = carry div limbBase

proc appendBigUint(targetBuffer: var string, number: BigUint) =
  let highIndex = number.len - 1
  targetBuffer.add($number[highIndex])
  var digitBlock: array[limbDigits, char]
  for limbIndex in countdown(highIndex - 1, 0):
    var remainingDigits = int(number[limbIndex])
    for digitIndex in countdown(limbDigits - 1, 0):
      digitBlock[digitIndex] = char(zeroCharCode + (remainingDigits mod 10))
      remainingDigits = remainingDigits div 10
    for digitIndex in 0 ..< limbDigits:
      targetBuffer.add digitBlock[digitIndex]

proc integerSquareRoot(value: int64): int64 =
  if value <= 0'i64:
    return 0'i64
  var lowBound = 1'i64
  var highBound = min(value, 3037000499'i64)
  var bestRoot = 0'i64
  while lowBound <= highBound:
    let midValue = lowBound + (highBound - lowBound) div 2'i64
    if midValue * midValue <= value:
      bestRoot = midValue
      lowBound = midValue + 1'i64
    else:
      highBound = midValue - 1'i64
  return bestRoot

proc pellSolution(value: int64): tuple[xValue: BigUint, yValue: BigUint] =
  let wholePart = integerSquareRoot(value)
  if value <= 1'i64 or wholePart * wholePart == value:
    return (toBigUint(1'i64), toBigUint(0'i64))
  var previousNumerator = toBigUint(1'i64)
  var currentNumerator = toBigUint(wholePart)
  var previousDenominator = toBigUint(0'i64)
  var currentDenominator = toBigUint(1'i64)
  var numerator = 0'i64
  var denominator = 1'i64
  var term = wholePart
  var stepCount = 0
  var completedCycles = 0
  while true:
    numerator = denominator * term - numerator
    denominator = (value - numerator * numerator) div denominator
    term = (wholePart + numerator) div denominator
    stepCount += 1
    if term == 2'i64 * wholePart:
      if completedCycles == 1 or (stepCount mod 2) == 0:
        break
      completedCycles = 1
    let nextNumerator = multiplyAdd(term, currentNumerator, previousNumerator)
    let nextDenominator = multiplyAdd(term, currentDenominator, previousDenominator)
    previousNumerator = currentNumerator
    currentNumerator = nextNumerator
    previousDenominator = currentDenominator
    currentDenominator = nextDenominator
  return (currentNumerator, currentDenominator)

proc formatPairLine(xValue: BigUint, yValue: BigUint): string =
  result = newStringOfCap(64)
  appendBigUint(result, xValue)
  result.add ' '
  appendBigUint(result, yValue)
  result.add '\n'

let inputData = readInputBuffer()
var scanPos = 0
var outputBuffer = newStringOfCap(flushBlockBytes)
var hasCached: array[cacheLimit + 1, bool]
var cachedLines: array[cacheLimit + 1, string]

var caseCount = 0'i64
if readNextInt(inputData, scanPos, caseCount):
  var remainingCases = caseCount
  while remainingCases > 0'i64:
    remainingCases -= 1'i64
    var coefficient = 0'i64
    if not readNextInt(inputData, scanPos, coefficient):
      break
    if coefficient >= 0'i64 and coefficient <= int64(cacheLimit):
      let cacheIndex = int(coefficient)
      if not hasCached[cacheIndex]:
        let solution = pellSolution(coefficient)
        cachedLines[cacheIndex] = formatPairLine(solution.xValue, solution.yValue)
        hasCached[cacheIndex] = true
      outputBuffer.add cachedLines[cacheIndex]
    else:
      let solution = pellSolution(coefficient)
      appendBigUint(outputBuffer, solution.xValue)
      outputBuffer.add ' '
      appendBigUint(outputBuffer, solution.yValue)
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
