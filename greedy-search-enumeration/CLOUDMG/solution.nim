{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxDemandValue = 2000
const arrayCapacity = maxDemandValue + 5
const smallSortLimit = 256
const segShift = 11
const segMask = (1'i64 shl segShift) - 1'i64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    return 0
  var parsedValue = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    parsedValue = parsedValue * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return parsedValue

var outputBuffer = ""

proc appendAnswer(answerValue: int64) =
  outputBuffer.add $answerValue
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var demandCount: array[arrayCapacity, int]
var demandPrice: array[arrayCapacity, int]
var touchedDemands: array[arrayCapacity, int]
var groupPrices: array[arrayCapacity, int64]
var groupPrefix: array[arrayCapacity, int64]
var hullQueue: array[arrayCapacity, int]
var hullIntercept: array[arrayCapacity, int64]
var groupCount = 0

proc runPenalizedDp(penaltyValue: int64, lastCount: var int): int64 =
  var headIndex = 0
  var tailIndex = 0
  hullIntercept[0] = 0'i64
  hullQueue[tailIndex] = 0
  tailIndex += 1
  var lastCost = 0'i64
  for groupIndex in 1..groupCount:
    let priceValue = groupPrices[groupIndex]
    let queryPoint = priceValue shl segShift
    while headIndex + 1 < tailIndex:
      let firstCandidate = hullQueue[headIndex]
      let secondCandidate = hullQueue[headIndex + 1]
      let firstValue = hullIntercept[firstCandidate] - groupPrefix[firstCandidate] * queryPoint
      let secondValue = hullIntercept[secondCandidate] - groupPrefix[secondCandidate] * queryPoint
      if firstValue >= secondValue:
        headIndex += 1
      else:
        break
    let bestCandidate = hullQueue[headIndex]
    let baseCost = groupPrefix[groupIndex] * priceValue + penaltyValue
    let candidateValue = hullIntercept[bestCandidate] - groupPrefix[bestCandidate] * queryPoint
    let packedState = (baseCost shl segShift) + 1'i64 + candidateValue
    lastCost = packedState shr segShift
    lastCount = int(packedState and segMask)
    hullIntercept[groupIndex] = packedState
    while headIndex + 1 < tailIndex:
      let leftLine = hullQueue[tailIndex - 2]
      let midLine = hullQueue[tailIndex - 1]
      let deltaMidLeft = hullIntercept[midLine] - hullIntercept[leftLine]
      let deltaNewMid = packedState - hullIntercept[midLine]
      let slopeNewMid = groupPrefix[groupIndex] - groupPrefix[midLine]
      let slopeMidLeft = groupPrefix[midLine] - groupPrefix[leftLine]
      if deltaMidLeft * slopeNewMid >= deltaNewMid * slopeMidLeft:
        tailIndex -= 1
      else:
        break
    hullQueue[tailIndex] = groupIndex
    tailIndex += 1
  return lastCost

proc solveCase(serverCount: int, maxTypes: int): int64 =
  var touchedCount = 0
  var minDemand = maxDemandValue
  var maxDemand = 0
  for i in 0..<serverCount:
    let demandValue = nextInt(inputData, scanPos)
    let priceValue = nextInt(inputData, scanPos)
    if demandCount[demandValue] == 0:
      demandPrice[demandValue] = priceValue
      touchedDemands[touchedCount] = demandValue
      touchedCount += 1
      if demandValue < minDemand:
        minDemand = demandValue
      if demandValue > maxDemand:
        maxDemand = demandValue
    demandCount[demandValue] += 1

  groupCount = 0
  groupPrefix[0] = 0'i64
  if touchedCount <= smallSortLimit:
    for outerIdx in 1..<touchedCount:
      let keyDemand = touchedDemands[outerIdx]
      var innerIdx = outerIdx - 1
      while innerIdx >= 0 and touchedDemands[innerIdx] > keyDemand:
        touchedDemands[innerIdx + 1] = touchedDemands[innerIdx]
        innerIdx -= 1
      touchedDemands[innerIdx + 1] = keyDemand
    for idx in 0..<touchedCount:
      let demandValue = touchedDemands[idx]
      let countValue = int64(demandCount[demandValue])
      let priceValue = int64(demandPrice[demandValue])
      demandCount[demandValue] = 0
      if groupCount > 0 and groupPrices[groupCount] == priceValue:
        groupPrefix[groupCount] += countValue
      else:
        groupCount += 1
        groupPrices[groupCount] = priceValue
        groupPrefix[groupCount] = groupPrefix[groupCount - 1] + countValue
  else:
    for demandValue in minDemand..maxDemand:
      let rawCount = demandCount[demandValue]
      if rawCount > 0:
        let countValue = int64(rawCount)
        let priceValue = int64(demandPrice[demandValue])
        demandCount[demandValue] = 0
        if groupCount > 0 and groupPrices[groupCount] == priceValue:
          groupPrefix[groupCount] += countValue
        else:
          groupCount += 1
          groupPrices[groupCount] = priceValue
          groupPrefix[groupCount] = groupPrefix[groupCount - 1] + countValue

  if maxTypes >= groupCount:
    var exactTotal = 0'i64
    for idx in 1..groupCount:
      exactTotal += (groupPrefix[idx] - groupPrefix[idx - 1]) * groupPrices[idx]
    return exactTotal

  if maxTypes == 1:
    return groupPrefix[groupCount] * groupPrices[groupCount]

  let targetTypes = int64(maxTypes)
  var lowPenalty = 1'i64
  var highPenalty = groupPrefix[groupCount] * groupPrices[groupCount]
  var bestPenalty = highPenalty
  var bestTotal = 0'i64
  while lowPenalty <= highPenalty:
    let midPenalty = (lowPenalty + highPenalty) shr 1
    var usedTypes = 0
    let totalWithPenalty = runPenalizedDp(midPenalty, usedTypes)
    if usedTypes <= maxTypes:
      bestPenalty = midPenalty
      bestTotal = totalWithPenalty
      highPenalty = midPenalty - 1'i64
    else:
      lowPenalty = midPenalty + 1'i64
  return bestTotal - bestPenalty * targetTypes

while true:
  let serverCount = nextInt(inputData, scanPos)
  let maxTypes = nextInt(inputData, scanPos)
  if serverCount == 0 and maxTypes == 0:
    break
  appendAnswer(solveCase(serverCount, maxTypes))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
