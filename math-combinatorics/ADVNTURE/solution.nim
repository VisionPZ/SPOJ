{.push checks: off.}
{.passC: "-O3".}

const modValue = 1000000007'i64
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxActivityCount = 10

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
var boundA = newSeq[int](caseCount)
var boundB = newSeq[int](caseCount)
var boundC = newSeq[int](caseCount)
var activityCount = newSeq[int](caseCount)
var usedActivity: array[maxActivityCount + 1, bool]
var maxCoord = 0

for queryIdx in 0..<caseCount:
  let limitA = nextInt(inputData, scanPos)
  let limitB = nextInt(inputData, scanPos)
  let limitC = nextInt(inputData, scanPos)
  let activity = nextInt(inputData, scanPos)
  boundA[queryIdx] = limitA
  boundB[queryIdx] = limitB
  boundC[queryIdx] = limitC
  activityCount[queryIdx] = activity
  if activity >= 2 and activity <= maxActivityCount:
    usedActivity[activity] = true
  if limitA > maxCoord:
    maxCoord = limitA
  if limitB > maxCoord:
    maxCoord = limitB
  if limitC > maxCoord:
    maxCoord = limitC

var needTable = false
for activity in 2..maxActivityCount:
  if usedActivity[activity]:
    needTable = true
    break

var prefixRows: array[maxActivityCount + 1, seq[int32]]

if needTable and maxCoord > 0:
  var mobius = newSeq[int8](maxCoord + 1)
  var isComposite = newSeq[bool](maxCoord + 1)
  var primes = newSeq[int]()
  mobius[1] = 1
  for candidate in 2..maxCoord:
    if not isComposite[candidate]:
      primes.add candidate
      mobius[candidate] = -1
    for prime in primes:
      let multiple = candidate * prime
      if multiple > maxCoord:
        break
      isComposite[multiple] = true
      if candidate mod prime == 0:
        mobius[multiple] = 0
        break
      mobius[multiple] = -mobius[candidate]

  var powers = newSeq[int64](maxCoord + 1)
  var convolution = newSeq[int64](maxCoord + 1)
  for activity in 2..maxActivityCount:
    if not usedActivity[activity]:
      continue
    powers[0] = 1
    let base = int64(activity)
    for exponent in 1..maxCoord:
      powers[exponent] = (powers[exponent - 1] * base) mod modValue
    for idx in 1..maxCoord:
      convolution[idx] = 0
    for divisor in 1..maxCoord:
      let muSign = mobius[divisor]
      if muSign == 0:
        continue
      var quotient = 1
      var multiple = divisor
      if muSign > 0:
        while multiple <= maxCoord:
          convolution[multiple] += powers[quotient]
          quotient += 1
          multiple += divisor
      else:
        while multiple <= maxCoord:
          convolution[multiple] -= powers[quotient]
          quotient += 1
          multiple += divisor
    prefixRows[activity] = newSeq[int32](maxCoord + 1)
    var running = 0'i64
    for idx in 1..maxCoord:
      var term = convolution[idx] mod modValue
      if term < 0:
        term += modValue
      running += term
      if running >= modValue:
        running -= modValue
      prefixRows[activity][idx] = int32(running)

for queryIdx in 0..<caseCount:
  let limitA = boundA[queryIdx]
  let limitB = boundB[queryIdx]
  let limitC = boundC[queryIdx]
  let activity = activityCount[queryIdx]
  var maxSide = limitA
  if limitB > maxSide:
    maxSide = limitB
  if limitC > maxSide:
    maxSide = limitC
  var answer = 0'i64
  if maxSide > 0:
    if activity == 1:
      answer = (int64(limitA + 1) * int64(limitB + 1) * int64(limitC + 1) - 1'i64) mod modValue
    else:
      var leftPos = 1
      while leftPos <= maxSide:
        let quotA = limitA div leftPos
        let quotB = limitB div leftPos
        let quotC = limitC div leftPos
        var rightPos = maxSide
        if quotA > 0:
          let nextA = limitA div quotA
          if nextA < rightPos:
            rightPos = nextA
        if quotB > 0:
          let nextB = limitB div quotB
          if nextB < rightPos:
            rightPos = nextB
        if quotC > 0:
          let nextC = limitC div quotC
          if nextC < rightPos:
            rightPos = nextC
        var blockSum = int64(prefixRows[activity][rightPos]) - int64(prefixRows[activity][leftPos - 1])
        if blockSum < 0:
          blockSum += modValue
        let tripleCount = (int64(quotA + 1) * int64(quotB + 1) * int64(quotC + 1) - 1'i64) mod modValue
        answer = (answer + tripleCount * blockSum) mod modValue
        leftPos = rightPos + 1
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
