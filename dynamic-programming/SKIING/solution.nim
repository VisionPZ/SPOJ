{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxRacers = 305

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + ord(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextFloat(data: string, pos: var int): float64 =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var sign = 1.0
  if pos < data.len and (data[pos] == '-' or data[pos] == '+'):
    if data[pos] == '-':
      sign = -1.0
    pos += 1
  var value = 0.0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10.0 + float64(ord(data[pos]) - firstDigitValue)
    pos += 1
  if pos < data.len and data[pos] == '.':
    pos += 1
    var frac = 0.0
    var divisor = 1.0
    var fracDigits = 0
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if fracDigits < 15:
        frac = frac * 10.0 + float64(ord(data[pos]) - firstDigitValue)
        divisor *= 10.0
        fracDigits += 1
      pos += 1
    if divisor > 1.0:
      value += frac / divisor
  if pos < data.len and (data[pos] == 'e' or data[pos] == 'E'):
    pos += 1
    var expSign = 1
    if pos < data.len and (data[pos] == '-' or data[pos] == '+'):
      if data[pos] == '-':
        expSign = -1
      pos += 1
    var expVal = 0
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      expVal = expVal * 10 + ord(data[pos]) - firstDigitValue
      pos += 1
    var factor = 1.0
    var power = 10.0
    var remaining = expVal
    while remaining > 0:
      if (remaining and 1) == 1:
        factor *= power
      power *= power
      remaining = remaining shr 1
    if expSign < 0:
      value /= factor
    else:
      value *= factor
  return sign * value

proc insertionSort(values: var seq[float64]) =
  for right in 1..<values.len:
    let key = values[right]
    var left = right - 1
    while left >= 0 and values[left] > key:
      values[left + 1] = values[left]
      left -= 1
    values[left + 1] = key

proc formatFixed10(rawValue: float64): string =
  var clamped = rawValue
  if clamped < 0.0:
    clamped = 0.0
  if clamped > 1.0:
    clamped = 1.0
  let scaled = int64(clamped * 10000000000.0 + 0.5)
  if scaled >= 10000000000'i64:
    return "1.0000000000"
  result = "0."
  var place = 1000000000'i64
  var rem = scaled
  for digitIndex in 0..<10:
    let digit = rem div place
    result.add char(firstDigitValue + int(digit))
    rem = rem - digit * place
    place = place div 10

proc solveWinProbability(racerCount: int, startTimes: seq[float64], finishTimes: seq[float64]): float64 =
  if racerCount <= 1:
    return 1.0
  let leftBound = startTimes[0]
  var rightBound = finishTimes[0]
  for racerIndex in 1..<racerCount:
    if finishTimes[racerIndex] < rightBound:
      rightBound = finishTimes[racerIndex]
  if rightBound <= leftBound:
    return 0.0

  var breakpoints: seq[float64] = @[]
  breakpoints.add leftBound
  breakpoints.add rightBound
  for racerIndex in 1..<racerCount:
    let startPos = startTimes[racerIndex]
    if startPos > leftBound and startPos < rightBound:
      breakpoints.add startPos
  insertionSort(breakpoints)

  var uniquePoints: seq[float64] = @[]
  uniquePoints.add breakpoints[0]
  for pointIndex in 1..<breakpoints.len:
    if breakpoints[pointIndex] > uniquePoints[uniquePoints.len - 1]:
      uniquePoints.add breakpoints[pointIndex]

  var coeffs: array[maxRacers, float64]
  var integralSum = 0.0
  for segIndex in 0..<(uniquePoints.len - 1):
    let segLeft = uniquePoints[segIndex]
    let segRight = uniquePoints[segIndex + 1]
    let segWidth = segRight - segLeft
    var degree = 0
    coeffs[0] = 1.0
    for racerIndex in 1..<racerCount:
      if startTimes[racerIndex] <= segLeft and finishTimes[racerIndex] >= segRight:
        let span = finishTimes[racerIndex] - startTimes[racerIndex]
        let leftProb = (finishTimes[racerIndex] - segLeft) / span
        let rightProb = (finishTimes[racerIndex] - segRight) / span
        degree += 1
        let invDegree = 1.0 / float64(degree)
        let leftStep = leftProb * invDegree
        let rightStep = rightProb * invDegree
        coeffs[degree] = rightProb * coeffs[degree - 1]
        var coeffIndex = degree - 1
        while coeffIndex >= 1:
          coeffs[coeffIndex] =
            float64(degree - coeffIndex) * leftStep * coeffs[coeffIndex] +
            float64(coeffIndex) * rightStep * coeffs[coeffIndex - 1]
          coeffIndex -= 1
        coeffs[0] = leftProb * coeffs[0]
    var polySum = 0.0
    for coeffIndex in 0..degree:
      polySum += coeffs[coeffIndex]
    integralSum += segWidth * polySum / float64(degree + 1)

  let firstSpan = finishTimes[0] - startTimes[0]
  return integralSum / firstSpan

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let racerCount = nextInt(inputData, scanPos)
var startTimes = newSeq[float64](racerCount)
var finishTimes = newSeq[float64](racerCount)
for racerIndex in 0..<racerCount:
  startTimes[racerIndex] = nextFloat(inputData, scanPos)
  finishTimes[racerIndex] = nextFloat(inputData, scanPos)

let answer = solveWinProbability(racerCount, startTimes, finishTimes)
appendOutput(formatFixed10(answer))
outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
