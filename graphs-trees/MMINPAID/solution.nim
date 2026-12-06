{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const unreachableCost = 1000000000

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

let cityCount = nextInt(inputData, scanPos)
let roadCount = nextInt(inputData, scanPos)
var roadStarts = newSeq[int](roadCount)
var roadEnds = newSeq[int](roadCount)
var roadPayCities = newSeq[int](roadCount)
var roadAdvancePrices = newSeq[int](roadCount)
var roadArrivalPrices = newSeq[int](roadCount)
for roadIndex in 0 .. roadCount - 1:
  roadStarts[roadIndex] = nextInt(inputData, scanPos) - 1
  roadEnds[roadIndex] = nextInt(inputData, scanPos) - 1
  roadPayCities[roadIndex] = nextInt(inputData, scanPos) - 1
  roadAdvancePrices[roadIndex] = nextInt(inputData, scanPos)
  roadArrivalPrices[roadIndex] = nextInt(inputData, scanPos)

let maskCount = 1 shl cityCount
let stateCount = maskCount * cityCount
var bestCosts = newSeq[int](stateCount)
for stateIndex in 0 .. stateCount - 1:
  bestCosts[stateIndex] = unreachableCost
bestCosts[cityCount] = 0

var cityCosts = newSeq[int](cityCount)
var settledCities = newSeq[bool](cityCount)
var answer = unreachableCost

for visitedMask in 1 .. maskCount - 1:
  for cityIndex in 0 .. cityCount - 1:
    cityCosts[cityIndex] = bestCosts[visitedMask * cityCount + cityIndex]
    settledCities[cityIndex] = false
  var settleStep = 0
  while settleStep < cityCount:
    settleStep += 1
    var closestCity = -1
    var closestCost = unreachableCost
    for cityIndex in 0 .. cityCount - 1:
      if not settledCities[cityIndex] and cityCosts[cityIndex] < closestCost:
        closestCost = cityCosts[cityIndex]
        closestCity = cityIndex
    if closestCity < 0:
      break
    settledCities[closestCity] = true
    if closestCity == cityCount - 1 and closestCost < answer:
      answer = closestCost
    for roadIndex in 0 .. roadCount - 1:
      if roadStarts[roadIndex] != closestCity:
        continue
      var travelCost = roadArrivalPrices[roadIndex]
      if (visitedMask and (1 shl roadPayCities[roadIndex])) != 0:
        travelCost = roadAdvancePrices[roadIndex]
      let nextCity = roadEnds[roadIndex]
      let nextCost = closestCost + travelCost
      let nextCityBit = 1 shl nextCity
      if (visitedMask and nextCityBit) != 0:
        if nextCost < cityCosts[nextCity]:
          cityCosts[nextCity] = nextCost
      else:
        let nextMask = visitedMask or nextCityBit
        let nextStateIndex = nextMask * cityCount + nextCity
        if nextCost < bestCosts[nextStateIndex]:
          bestCosts[nextStateIndex] = nextCost

if answer >= unreachableCost:
  appendOutput("impossible\n")
else:
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
