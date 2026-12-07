{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 16
const unreachableCost = 1000000000

var outputBuffer = newString(flushBlockBytes)
var outputUsed = 0

proc flushOutput() =
  if outputUsed > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputUsed)
    outputUsed = 0

proc appendCharacter(value: char) =
  if outputUsed >= flushBlockBytes:
    flushOutput()
  outputBuffer[outputUsed] = value
  outputUsed += 1

proc appendText(text: string) =
  for textIndex in 0 .. text.len - 1:
    appendCharacter(text[textIndex])

proc appendInteger(value: int) =
  if outputUsed + 24 > flushBlockBytes:
    flushOutput()
  if value == 0:
    outputBuffer[outputUsed] = '0'
    outputUsed += 1
    return
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = char(48 + remaining mod 10)
    remaining = remaining div 10
    digitCount += 1
  while digitCount > 0:
    digitCount -= 1
    outputBuffer[outputUsed] = digits[digitCount]
    outputUsed += 1

proc readAllInput(): string =
  var capacity = readChunkBytes
  result = newString(capacity)
  var length = 0
  while true:
    if length == capacity:
      capacity = capacity * 2
      result.setLen(capacity)
    let readCount = stdin.readBuffer(cast[pointer](addr result[length]), capacity - length)
    if readCount <= 0:
      break
    length += readCount
  result.setLen(length)

proc nextInteger(data: string, cursor: var int): int =
  let length = data.len
  var position = cursor
  if position >= length:
    cursor = length
    return 0
  let bytes = cast[ptr UncheckedArray[char]](unsafeAddr data[0])
  while position < length and (bytes[position] < '0' or bytes[position] > '9'):
    position += 1
  var value = 0
  while position < length and bytes[position] >= '0' and bytes[position] <= '9':
    value = value * 10 + (ord(bytes[position]) - 48)
    position += 1
  cursor = position
  return value

let inputData = readAllInput()
var scanPosition = 0
let cityCount = nextInteger(inputData, scanPosition)
let roadCount = nextInteger(inputData, scanPosition)

var roadStarts = newSeq[int](roadCount)
var roadEnds = newSeq[int](roadCount)
var roadPayCities = newSeq[int](roadCount)
var roadVisitedPrices = newSeq[int](roadCount)
var roadUnvisitedPrices = newSeq[int](roadCount)

for roadIndex in 0 .. roadCount - 1:
  roadStarts[roadIndex] = nextInteger(inputData, scanPosition) - 1
  roadEnds[roadIndex] = nextInteger(inputData, scanPosition) - 1
  roadPayCities[roadIndex] = nextInteger(inputData, scanPosition) - 1
  let visitedPrice = nextInteger(inputData, scanPosition)
  let unvisitedPrice = nextInteger(inputData, scanPosition)
  roadVisitedPrices[roadIndex] = min(visitedPrice, unvisitedPrice)
  roadUnvisitedPrices[roadIndex] = unvisitedPrice

var answer = unreachableCost

if cityCount <= 1:
  answer = 0
else:
  let maskCount = 1 shl cityCount
  let stateCount = maskCount * cityCount
  var bestCosts = newSeq[int](stateCount)
  for stateIndex in 0 .. stateCount - 1:
    bestCosts[stateIndex] = unreachableCost
  bestCosts[cityCount] = 0

  var cityCosts = newSeq[int](cityCount)
  var settledCities = newSeq[bool](cityCount)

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
        var travelCost = roadUnvisitedPrices[roadIndex]
        if (visitedMask and (1 shl roadPayCities[roadIndex])) != 0:
          travelCost = roadVisitedPrices[roadIndex]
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
  appendText("impossible")
else:
  appendInteger(answer)
appendCharacter('\n')
flushOutput()
