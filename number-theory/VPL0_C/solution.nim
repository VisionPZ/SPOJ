{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
var numberLimits = newSeq[int](caseCount)
var progressionSteps = newSeq[int](caseCount)
var largestLimit = 0
for caseIndex in 0 .. caseCount - 1:
  let numberLimit = nextInt(inputData, scanPos)
  let progressionStep = nextInt(inputData, scanPos)
  numberLimits[caseIndex] = numberLimit
  progressionSteps[caseIndex] = progressionStep
  if numberLimit > largestLimit:
    largestLimit = numberLimit

var stepLargestLimit = newSeq[int](101)
var stepPresent = newSeq[bool](101)
for caseIndex in 0 .. caseCount - 1:
  let progressionStep = progressionSteps[caseIndex]
  stepPresent[progressionStep] = true
  if numberLimits[caseIndex] > stepLargestLimit[progressionStep]:
    stepLargestLimit[progressionStep] = numberLimits[caseIndex]

var smallestFactor = newSeq[int16](largestLimit + 1)
var factorCandidate = 2
while factorCandidate * factorCandidate <= largestLimit:
  if smallestFactor[factorCandidate] == 0:
    var multiple = factorCandidate * factorCandidate
    while multiple <= largestLimit:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = int16(factorCandidate)
      multiple += factorCandidate
  factorCandidate += 1

proc countDivisors(value: int, smallestFactor: seq[int16]): int =
  var remaining = value
  var total = 1
  while smallestFactor[remaining] != 0:
    let prime = int(smallestFactor[remaining])
    var exponent = 0
    while remaining mod prime == 0:
      remaining = remaining div prime
      exponent += 1
    total = total * (exponent + 1)
  if remaining > 1:
    total = total * 2
  return total

var prefixValues = newSeq[seq[int]](101)
var prefixCounts = newSeq[seq[int]](101)
for progressionStep in 0 .. 100:
  if not stepPresent[progressionStep]:
    continue
  let numberLimit = stepLargestLimit[progressionStep]
  var bestValues = newSeq[int]()
  var bestCounts = newSeq[int]()
  var termIndex = 0
  var bestValue = 0
  var bestCount = 0
  while true:
    let termValue = 1 + termIndex * progressionStep + termIndex * (termIndex + 1) div 2
    if termValue > numberLimit:
      break
    let divisorCount = countDivisors(termValue, smallestFactor)
    if divisorCount > bestCount:
      bestCount = divisorCount
      bestValue = termValue
    bestValues.add bestValue
    bestCounts.add bestCount
    termIndex += 1
  prefixValues[progressionStep] = bestValues
  prefixCounts[progressionStep] = bestCounts

proc lastTermIndex(numberLimit: int, progressionStep: int): int =
  var high = 0
  while 1 + high * progressionStep + high * (high + 1) div 2 <= numberLimit:
    high = high * 2 + 1
  var low = 0
  while low < high:
    let middle = (low + high + 1) div 2
    let termValue = 1 + middle * progressionStep + middle * (middle + 1) div 2
    if termValue <= numberLimit:
      low = middle
    else:
      high = middle - 1
  return low

for caseIndex in 0 .. caseCount - 1:
  let progressionStep = progressionSteps[caseIndex]
  let termIndex = lastTermIndex(numberLimits[caseIndex], progressionStep)
  appendOutput("Scenario #" & $(caseIndex + 1) & ": " & $prefixValues[progressionStep][termIndex] & " " & $prefixCounts[progressionStep][termIndex])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
