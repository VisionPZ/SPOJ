{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const sieveLimit = 31623

var isComposite: array[sieveLimit + 1, bool]
var oddPrimes: array[3500, int64]
var oddPrimeCount = 0

proc buildPrimeTable() =
  var factor = 3
  while factor * factor <= sieveLimit:
    if not isComposite[factor]:
      var multiple = factor * factor
      let step = factor * 2
      while multiple <= sieveLimit:
        isComposite[multiple] = true
        multiple += step
    factor += 2
  var candidate = 3
  while candidate <= sieveLimit:
    if not isComposite[candidate]:
      oddPrimes[oddPrimeCount] = int64(candidate)
      oddPrimeCount += 1
    candidate += 2

proc computeGcd(firstValue, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue

proc powMod(baseValue, exponentValue, modulusValue: int64): int64 =
  var resultValue = 1'i64
  var currentBase = baseValue mod modulusValue
  var remainingExp = exponentValue
  while remainingExp > 0:
    if (remainingExp and 1) == 1:
      resultValue = (resultValue * currentBase) mod modulusValue
    currentBase = (currentBase * currentBase) mod modulusValue
    remainingExp = remainingExp shr 1
  return resultValue

proc intPow(baseValue: int64, exponentCount: int): int64 =
  var resultValue = 1'i64
  for j in 0..<exponentCount:
    resultValue *= baseValue
  return resultValue

proc countForPrimePower(primeValue: int64, primeExp: int, exponentA, targetB: int64): int64 =
  let powerMod = intPow(primeValue, primeExp)
  let reducedB = targetB mod powerMod
  if reducedB == 0:
    let minValuation = int((int64(primeExp) + exponentA - 1) div exponentA)
    return intPow(primeValue, primeExp - minValuation)
  var valuationB = 0
  var unitB = reducedB
  while unitB mod primeValue == 0:
    unitB = unitB div primeValue
    valuationB += 1
  if int64(valuationB) mod exponentA != 0:
    return 0
  let valuationX = int(int64(valuationB) div exponentA)
  let remainingExp = primeExp - valuationB
  let reducedMod = intPow(primeValue, remainingExp)
  let totientVal = intPow(primeValue, remainingExp - 1) * (primeValue - 1)
  let rootCount = computeGcd(exponentA, totientVal)
  if powMod(unitB, totientVal div rootCount, reducedMod) != 1:
    return 0
  return rootCount * intPow(primeValue, valuationB - valuationX)

proc solveCase(exponentA, targetB, paramK: int64): int64 =
  var remaining = paramK * 2 + 1
  var totalSolutions = 1'i64
  var idx = 0
  while idx < oddPrimeCount:
    let primeValue = oddPrimes[idx]
    if primeValue * primeValue > remaining:
      break
    if remaining mod primeValue == 0:
      var primeExp = 0
      while remaining mod primeValue == 0:
        remaining = remaining div primeValue
        primeExp += 1
      totalSolutions *= countForPrimePower(primeValue, primeExp, exponentA, targetB)
      if totalSolutions == 0:
        return 0
    idx += 1
  if remaining > 1:
    totalSolutions *= countForPrimePower(remaining, 1, exponentA, targetB)
  return totalSolutions

proc loadInputBytes(): string =
  var buffer = newString(1 shl 16)
  var chunk = newString(1 shl 16)
  var totalLen = 0
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], chunk.len)
    if bytesRead <= 0:
      break
    if totalLen + bytesRead > buffer.len:
      var nextCap = buffer.len * 2
      while nextCap < totalLen + bytesRead:
        nextCap *= 2
      buffer.setLen(nextCap)
    copyMem(addr buffer[totalLen], addr chunk[0], bytesRead)
    totalLen += bytesRead
  buffer.setLen(totalLen)
  return buffer

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value

var outputBuffer = newString(0)

proc appendAnswer(value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

buildPrimeTable()
let inputData = loadInputBytes()
var scanPos = 0
let caseCount = int(nextInt64(inputData, scanPos))
for i in 0..<caseCount:
  let exponentA = nextInt64(inputData, scanPos)
  let targetB = nextInt64(inputData, scanPos)
  let paramK = nextInt64(inputData, scanPos)
  appendAnswer(solveCase(exponentA, targetB, paramK))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
