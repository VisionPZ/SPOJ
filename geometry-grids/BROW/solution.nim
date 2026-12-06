{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc bestCost(cityCount: int, demands: seq[int], distances: seq[int], basePositions: var seq[int], positions: var seq[int], prefixWeights: var seq[int64], prefixWeightedPos: var seq[int64]): int64 =
  basePositions.setLen cityCount + 1
  positions.setLen cityCount * 2 + 1
  prefixWeights.setLen cityCount * 2 + 1
  prefixWeightedPos.setLen cityCount * 2 + 1
  basePositions[0] = 0
  for city in 2 .. cityCount:
    basePositions[city] = basePositions[city - 1] + distances[city - 1]
  let circuitLength = basePositions[cityCount] + distances[cityCount]
  prefixWeights[0] = 0
  prefixWeightedPos[0] = 0
  for slot in 1 .. cityCount * 2:
    let city = (slot - 1) mod cityCount + 1
    let slotWeight = int64(demands[city])
    positions[slot] = basePositions[city]
    if slot > cityCount:
      positions[slot] += circuitLength
    prefixWeights[slot] = prefixWeights[slot - 1] + slotWeight
    prefixWeightedPos[slot] = prefixWeightedPos[slot - 1] + slotWeight * int64(positions[slot])
  var answer = int64.high
  var rightSlot = 1
  for brewery in 1 .. cityCount:
    if rightSlot < brewery:
      rightSlot = brewery
    while rightSlot + 1 <= brewery + cityCount - 1 and
          2 * (positions[rightSlot + 1] - positions[brewery]) <= circuitLength:
      rightSlot += 1
    let lastSlot = brewery + cityCount - 1
    let clockwiseWeight = prefixWeights[rightSlot] - prefixWeights[brewery]
    let clockwiseTotal = prefixWeightedPos[rightSlot] - prefixWeightedPos[brewery]
    let clockwiseCost = clockwiseTotal - int64(positions[brewery]) * clockwiseWeight
    let counterWeight = prefixWeights[lastSlot] - prefixWeights[rightSlot]
    let counterTotal = prefixWeightedPos[lastSlot] - prefixWeightedPos[rightSlot]
    let counterCost = int64(circuitLength) * counterWeight - counterTotal + int64(positions[brewery]) * counterWeight
    let totalCost = clockwiseCost + counterCost
    if totalCost < answer:
      answer = totalCost
  return answer

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
var demands = newSeq[int](1)
var distances = newSeq[int](1)
var basePositions = newSeq[int](1)
var positions = newSeq[int](1)
var prefixWeights = newSeq[int64](1)
var prefixWeightedPos = newSeq[int64](1)
let caseCount = nextInt(inputData, scanPos)
for _ in 1 .. caseCount:
  let cityCount = nextInt(inputData, scanPos)
  demands.setLen cityCount + 1
  distances.setLen cityCount + 1
  for city in 1 .. cityCount:
    demands[city] = nextInt(inputData, scanPos)
    distances[city] = nextInt(inputData, scanPos)
  outputBuffer.add $bestCost(cityCount, demands, distances, basePositions, positions, prefixWeights, prefixWeightedPos)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
