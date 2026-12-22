{.push checks: off.}
{.passC: "-O3".}

import math

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  inverseDensity = 6.579736267392906
  sieveMargin = 4096
  maxDistinctPrimes = 10
  maxInclusionTerms = 1 shl maxDistinctPrimes

proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc buildTables(
  sieveLimit: int,
  smallestPrimeFactor: var seq[int32],
  prefixCount: var seq[int64]
) =
  smallestPrimeFactor = newSeq[int32](sieveLimit + 1)
  var totient = newSeq[int32](sieveLimit + 1)
  prefixCount = newSeq[int64](sieveLimit + 1)
  for candidate in 2..sieveLimit:
    if smallestPrimeFactor[candidate] == 0:
      smallestPrimeFactor[candidate] = int32(candidate)
      if candidate <= sieveLimit div candidate:
        var multiple = candidate * candidate
        while multiple <= sieveLimit:
          if smallestPrimeFactor[multiple] == 0:
            smallestPrimeFactor[multiple] = int32(candidate)
          multiple += candidate
  totient[1] = 1
  var runningTotal: int64 = 0
  for value in 2..sieveLimit:
    let prime = int(smallestPrimeFactor[value])
    if prime == value:
      totient[value] = int32(value - 1)
    else:
      let reduced = value div prime
      if int(smallestPrimeFactor[reduced]) == prime:
        totient[value] = totient[reduced] * int32(prime)
      else:
        totient[value] = totient[reduced] * int32(prime - 1)
    if value >= 3:
      runningTotal += int64(totient[value] shr 1)
      prefixCount[value] = runningTotal

proc findGroupSum(prefixCount: seq[int64], maxSum: int, targetRank: int64): int32 =
  var low = 3
  var high = maxSum
  while low < high:
    let mid = low + ((high - low) shr 1)
    if prefixCount[mid] >= targetRank:
      high = mid
    else:
      low = mid + 1
  result = int32(low)

proc findNumerator(
  groupSum: int32,
  rankInGroup: int32,
  smallestPrimeFactor: seq[int32]
): int32 =
  if rankInGroup == 1:
    return 1
  let upperBound = (groupSum - 1) div 2
  var primeFactors: array[maxDistinctPrimes, int32]
  var factorCount = 0
  var remaining = groupSum
  while remaining > 1:
    let prime = smallestPrimeFactor[remaining]
    primeFactors[factorCount] = prime
    inc factorCount
    while remaining mod prime == 0:
      remaining = remaining div prime
  var posDivisors: array[maxInclusionTerms, int32]
  var negDivisors: array[maxInclusionTerms, int32]
  var posCount = 1
  var negCount = 0
  posDivisors[0] = 1
  for factorIdx in 0..<factorCount:
    let prime = primeFactors[factorIdx]
    let limit = upperBound div prime
    let prevPos = posCount
    let prevNeg = negCount
    for posIdx in 0..<prevPos:
      let divisor = posDivisors[posIdx]
      if divisor <= limit:
        negDivisors[negCount] = divisor * prime
        inc negCount
    for negIdx in 0..<prevNeg:
      let divisor = negDivisors[negIdx]
      if divisor <= limit:
        posDivisors[posCount] = divisor * prime
        inc posCount
  var low = rankInGroup
  var high = upperBound
  while low < high:
    let mid = low + ((high - low) shr 1)
    var coprimeCount = mid
    for posIdx in 1..<posCount:
      coprimeCount += mid div posDivisors[posIdx]
    for negIdx in 0..<negCount:
      coprimeCount -= mid div negDivisors[negIdx]
    if coprimeCount >= rankInGroup:
      high = mid
    else:
      low = mid + 1
  result = low

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add '\n'

var scanPos = 0
let queryCount = int(readNextInt64(inputData, scanPos))
var queries = newSeq[int64](queryCount)
var maxQuery: int64 = 0
for queryIdx in 0..<queryCount:
  let targetRank = readNextInt64(inputData, scanPos)
  queries[queryIdx] = targetRank
  if targetRank > maxQuery:
    maxQuery = targetRank

var sieveLimit = 16
if maxQuery > 0:
  sieveLimit = int(sqrt(float64(maxQuery) * inverseDensity)) + sieveMargin
  if sieveLimit < 16:
    sieveLimit = 16

var smallestPrimeFactor: seq[int32]
var prefixCount: seq[int64]
if queryCount > 0 and maxQuery > 0:
  buildTables(sieveLimit, smallestPrimeFactor, prefixCount)
  while prefixCount[sieveLimit] < maxQuery:
    sieveLimit = sieveLimit + (sieveLimit shr 1) + sieveMargin
    buildTables(sieveLimit, smallestPrimeFactor, prefixCount)

var outputBuffer = newStringOfCap(flushBlockBytes)
for queryIdx in 0..<queryCount:
  let targetRank = queries[queryIdx]
  let groupSum = findGroupSum(prefixCount, sieveLimit, targetRank)
  let rankInGroup = targetRank - prefixCount[int(groupSum) - 1]
  let numerator = findNumerator(groupSum, int32(rankInGroup), smallestPrimeFactor)
  let denominator = groupSum - numerator
  outputBuffer.add $numerator
  outputBuffer.add ' '
  outputBuffer.add $denominator
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
