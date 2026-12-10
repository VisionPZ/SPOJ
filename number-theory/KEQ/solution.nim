{.push checks: off.}
{.passC: "-O3".}

{.emit: """
static unsigned long long keq_mul_mod(unsigned long long a, unsigned long long b, unsigned long long m) {
  return (unsigned long long)(((unsigned __int128)a * b) % m);
}
""".}

const flushBlockBytes = 1 shl 17
import tables

const primeBases = [2'i64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc mulMod(leftValue, rightValue, modulus: int64): int64 {.
    importc: "keq_mul_mod", nodecl.}

proc gcdIntegers(leftValue, rightValue: int64): int64 =
  var larger = leftValue
  var smaller = rightValue
  while smaller != 0:
    let remainder = larger mod smaller
    larger = smaller
    smaller = remainder
  if larger < 0:
    return -larger
  return larger

proc powerModulo(baseValue, exponentValue, modulus: int64): int64 =
  var powerResult = 1'i64 mod modulus
  var factor = baseValue mod modulus
  var exponentLeft = exponentValue
  while exponentLeft > 0:
    if (exponentLeft and 1) == 1:
      powerResult = mulMod(powerResult, factor, modulus)
    factor = mulMod(factor, factor, modulus)
    exponentLeft = exponentLeft shr 1
  return powerResult

proc isPrimeNumber(candidate: int64): bool =
  if candidate < 2:
    return false
  for baseValue in primeBases:
    if candidate == baseValue:
      return true
    if candidate mod baseValue == 0:
      return false
  var oddPart = candidate - 1
  var shiftCount = 0
  while (oddPart and 1) == 0:
    oddPart = oddPart shr 1
    shiftCount += 1
  for baseValue in primeBases:
    var observed = powerModulo(baseValue, oddPart, candidate)
    if observed == 1 or observed == candidate - 1:
      continue
    var roundIndex = 1
    var witnessPassed = false
    while roundIndex < shiftCount:
      observed = mulMod(observed, observed, candidate)
      if observed == candidate - 1:
        witnessPassed = true
        break
      roundIndex += 1
    if not witnessPassed:
      return false
  return true

proc pollardFactor(value: int64): int64 =
  if (value and 1) == 0:
    return 2
  if value mod 3 == 0:
    return 3
  var constantValue = 1'i64
  while true:
    var tortoise = 2'i64
    var hare = 2'i64
    var foundFactor = 1'i64
    var stepCount = 0
    while foundFactor == 1 and stepCount < 100000:
      tortoise = (mulMod(tortoise, tortoise, value) + constantValue) mod value
      hare = (mulMod(hare, hare, value) + constantValue) mod value
      hare = (mulMod(hare, hare, value) + constantValue) mod value
      var difference = tortoise - hare
      if difference < 0:
        difference = -difference
      foundFactor = gcdIntegers(difference, value)
      stepCount += 1
    if foundFactor > 1 and foundFactor < value:
      return foundFactor
    constantValue += 1

proc collectFactors(value: int64, factors: var seq[int64]) =
  if value <= 1:
    return
  if isPrimeNumber(value):
    factors.add value
    return
  let divisor = pollardFactor(value)
  collectFactors(divisor, factors)
  collectFactors(value div divisor, factors)

proc sortFactors(factors: var seq[int64]) =
  for sortIndex in 1 .. factors.len - 1:
    let keyFactor = factors[sortIndex]
    var scanIndex = sortIndex - 1
    while scanIndex >= 0 and factors[scanIndex] > keyFactor:
      factors[scanIndex + 1] = factors[scanIndex]
      scanIndex -= 1
    factors[scanIndex + 1] = keyFactor

proc orderOfTen(reducedDivisor: int64): int64 =
  let modulusValue = 9 * reducedDivisor
  var modulusFactors = newSeq[int64]()
  collectFactors(reducedDivisor, modulusFactors)
  modulusFactors.add 3
  modulusFactors.add 3
  sortFactors(modulusFactors)
  var phiValue = modulusValue
  var previousPrime = 0'i64
  for primeFactor in modulusFactors:
    if primeFactor != previousPrime:
      phiValue = phiValue div primeFactor * (primeFactor - 1)
      previousPrime = primeFactor
  var phiFactors = newSeq[int64]()
  collectFactors(phiValue, phiFactors)
  sortFactors(phiFactors)
  var exponentValue = phiValue
  previousPrime = 0
  for primeFactor in phiFactors:
    if primeFactor == previousPrime:
      continue
    previousPrime = primeFactor
    while exponentValue mod primeFactor == 0 and
          powerModulo(10, exponentValue div primeFactor, modulusValue) == 1:
      exponentValue = exponentValue div primeFactor
  return exponentValue

var orderCache = initTable[int64, int64]()

proc cachedOrder(reducedDivisor: int64): int64 =
  if orderCache.hasKey(reducedDivisor):
    return orderCache[reducedDivisor]
  let orderValue = orderOfTen(reducedDivisor)
  orderCache[reducedDivisor] = orderValue
  return orderValue

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. int(caseCount) - 1:
  let maxDigits = nextInt(inputData, scanPos)
  let divisorCount = int(nextInt(inputData, scanPos))
  var divisors = newSeq[int64](divisorCount)
  for divisorIndex in 0 .. divisorCount - 1:
    divisors[divisorIndex] = nextInt(inputData, scanPos)
  var bestLength = 1'i64
  var bestDigit = 0'i64
  for divisor in divisors:
    for digit in 1 .. 9:
      let digitValue = int64(digit)
      let sharedFactor = gcdIntegers(divisor, digitValue)
      let reducedDivisor = divisor div sharedFactor
      if reducedDivisor mod 2 == 0 or reducedDivisor mod 5 == 0:
        continue
      if reducedDivisor == 1:
        let candidateLength = maxDigits
        if candidateLength > bestLength or
           (candidateLength == bestLength and digitValue > bestDigit):
          bestLength = candidateLength
          bestDigit = digitValue
        continue
      let periodLength = cachedOrder(reducedDivisor)
      let candidateLength = (maxDigits div periodLength) * periodLength
      if candidateLength >= 1 and
         (candidateLength > bestLength or
          (candidateLength == bestLength and digitValue > bestDigit)):
        bestLength = candidateLength
        bestDigit = digitValue
  appendOutput($bestLength & " " & $bestDigit)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
