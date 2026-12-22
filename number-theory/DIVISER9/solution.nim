{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import math, algorithm

const answerModulo = 1000000007'i64
const sieveLimit = 10000000
const maxAnswerPrimes = 64

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextNumber(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  value

var isComposite = newSeq[bool](sieveLimit + 1)
var smallPrimes: seq[int] = @[]
for value in 2..sieveLimit:
  if not isComposite[value]:
    smallPrimes.add value
    if value <= sieveLimit div value:
      var multiple = value * value
      while multiple <= sieveLimit:
        isComposite[multiple] = true
        multiple += value

var primeLogs: seq[float] = @[]
var primeCursor = 1
while primeCursor < smallPrimes.len and primeLogs.len < maxAnswerPrimes:
  primeLogs.add ln(float(smallPrimes[primeCursor]))
  inc primeCursor

proc factorize(value: int64): seq[(int64, int)] =
  var remaining = value
  var primeIndex = 0
  while primeIndex < smallPrimes.len and
      int64(smallPrimes[primeIndex]) * int64(smallPrimes[primeIndex]) <= remaining:
    let prime = int64(smallPrimes[primeIndex])
    if remaining mod prime == 0:
      var exponent = 0
      while remaining mod prime == 0:
        remaining = remaining div prime
        inc exponent
      result.add (prime, exponent)
    inc primeIndex
  if remaining > 1:
    result.add (remaining, 1)

proc makeDivisors(factors: seq[(int64, int)]): seq[int64] =
  result = @[1'i64]
  for item in factors:
    let prime = item[0]
    let exponent = item[1]
    var expanded: seq[int64] = @[]
    var power = 1'i64
    for _ in 0..exponent:
      for divisor in result:
        expanded.add divisor * power
      power = power * prime
    result = expanded
  result.sort(cmp[int64])

var divisorList: seq[int64] = @[]
var valueFactors: seq[(int64, int)] = @[]
var remainingCounts: seq[int] = @[]
var bestLog = 1e300
var bestFactors: seq[int64] = @[]

proc consume(factorValue: int64, direction: int) =
  var reduced = factorValue
  for index in 0..<valueFactors.len:
    let prime = valueFactors[index][0]
    while reduced mod prime == 0:
      reduced = reduced div prime
      remainingCounts[index] = remainingCounts[index] - direction

proc lowerBound(remaining: int64, primeIndex: int): float =
  if remaining <= 1:
    return 0.0
  var productOfLogs = 1.0
  var logSum = 0.0
  var position = 0
  result = 1e300
  for index in countdown(valueFactors.len - 1, 0):
    for _ in 0..<remainingCounts[index]:
      let term = primeLogs[primeIndex + position]
      productOfLogs *= term
      logSum += term
      inc position
      let mu = pow(float(remaining) * productOfLogs, 1.0 / float(position))
      let candidate = float(position) * mu - logSum
      if candidate < result:
        result = candidate

proc search(remaining: int64, maxFactor: int64, logSum: float,
    chosen: var seq[int64]) =
  if logSum + lowerBound(remaining, chosen.len) >= bestLog:
    return
  if remaining == 1:
    bestLog = logSum
    bestFactors = @chosen
    return
  for factor in divisorList:
    if factor < 2:
      continue
    if factor > maxFactor:
      break
    if remaining mod factor != 0:
      continue
    consume(factor, 1)
    chosen.add factor
    let reduced = remaining div factor
    search(reduced, min(factor, reduced),
        logSum + float(factor - 1) * primeLogs[chosen.len - 1], chosen)
    chosen.setLen(chosen.len - 1)
    consume(factor, -1)

proc modPow(base: int64, exponent: int64): int64 =
  var currentBase = base mod answerModulo
  var currentExponent = exponent
  result = 1
  while currentExponent > 0:
    if (currentExponent and 1) == 1:
      result = (result * currentBase) mod answerModulo
    currentBase = (currentBase * currentBase) mod answerModulo
    currentExponent = currentExponent shr 1

var cachedInputs: seq[int64] = @[]
var cachedAnswers: seq[int64] = @[]
var outputBuffer = ""

proc solve(value: int64): int64 =
  for index in 0..<cachedInputs.len:
    if cachedInputs[index] == value:
      return cachedAnswers[index]
  valueFactors = factorize(value)
  divisorList = makeDivisors(valueFactors)
  remainingCounts = newSeq[int](valueFactors.len)
  for index in 0..<valueFactors.len:
    remainingCounts[index] = valueFactors[index][1]
  var seedFactors: seq[int64] = @[]
  for index in countdown(valueFactors.len - 1, 0):
    for _ in 0..<remainingCounts[index]:
      seedFactors.add valueFactors[index][0]
  var seedLog = 0.0
  for index in 0..<seedFactors.len:
    seedLog += float(seedFactors[index] - 1) * primeLogs[index]
  bestLog = seedLog
  bestFactors = seedFactors
  var chosen: seq[int64] = @[]
  search(value, value, 0.0, chosen)
  var answer = 1'i64
  for index in 0..<bestFactors.len:
    answer = (answer * modPow(int64(smallPrimes[index + 1]), bestFactors[index] - 1)) mod answerModulo
  cachedInputs.add value
  cachedAnswers.add answer
  answer

while scanPos < inputData.len:
  let value = nextNumber()
  if value <= 0:
    continue
  outputBuffer.add $solve(value)
  outputBuffer.add '\n'

stdout.write outputBuffer
