{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maximumGridSize = 20
const unreachableCost = 1 shl 60

var inputData = newString(1 shl 12)
var inputLength = 0
var inputCapacity = inputData.len
while true:
  if inputLength == inputCapacity:
    inputCapacity = inputCapacity * 2
    inputData.setLen(inputCapacity)
  let readCount = stdin.readBuffer(addr inputData[inputLength], inputCapacity - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount
inputData.setLen(inputLength)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = newStringOfCap(flushBlockBytes + 32)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendCharacter(character: char) =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
  outputBuffer.add character

proc appendNumber(number: int) =
  if number == 0:
    appendCharacter('0')
    return
  var digits: array[12, char]
  var digitCount = 0
  var value = number
  while value > 0:
    digits[digitCount] = char(48 + value mod 10)
    digitCount += 1
    value = value div 10
  while digitCount > 0:
    digitCount -= 1
    appendCharacter(digits[digitCount])

var buildingHeights: array[maximumGridSize, array[maximumGridSize, int]]
var shortestTimes: array[maximumGridSize, array[maximumGridSize, int]]
var climbCandidates: array[maximumGridSize * maximumGridSize * 2 + 1, int]

proc minimumTime(climbLimit: int, gridSize: int): int =
  if climbLimit < buildingHeights[0][0]:
    return unreachableCost
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      shortestTimes[rowIndex][colIndex] = unreachableCost
  shortestTimes[0][0] = buildingHeights[0][0]
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      let spentTime = shortestTimes[rowIndex][colIndex]
      if spentTime == unreachableCost:
        continue
      if rowIndex + 1 < gridSize:
        let rise = buildingHeights[rowIndex + 1][colIndex] - buildingHeights[rowIndex][colIndex]
        if rise <= climbLimit:
          var stepCost = rise
          if stepCost < 0:
            stepCost = -stepCost
          let arrival = spentTime + stepCost
          if arrival < shortestTimes[rowIndex + 1][colIndex]:
            shortestTimes[rowIndex + 1][colIndex] = arrival
      if colIndex + 1 < gridSize:
        let rise = buildingHeights[rowIndex][colIndex + 1] - buildingHeights[rowIndex][colIndex]
        if rise <= climbLimit:
          var stepCost = rise
          if stepCost < 0:
            stepCost = -stepCost
          let arrival = spentTime + stepCost
          if arrival < shortestTimes[rowIndex][colIndex + 1]:
            shortestTimes[rowIndex][colIndex + 1] = arrival
  return shortestTimes[gridSize - 1][gridSize - 1]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let gridSize = nextInt(inputData, scanPos)
  let timeBudget = nextInt(inputData, scanPos)
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      buildingHeights[rowIndex][colIndex] = nextInt(inputData, scanPos)
  if buildingHeights[0][0] >= timeBudget:
    appendCharacter('N')
    appendCharacter('O')
  else:
    var candidateCount = 0
    climbCandidates[0] = buildingHeights[0][0]
    candidateCount = 1
    for rowIndex in 0 .. gridSize - 1:
      for colIndex in 0 .. gridSize - 1:
        if rowIndex > 0:
          let rise = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex - 1][colIndex]
          if rise > 0:
            climbCandidates[candidateCount] = rise
            candidateCount += 1
        if colIndex > 0:
          let rise = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex][colIndex - 1]
          if rise > 0:
            climbCandidates[candidateCount] = rise
            candidateCount += 1
    for index in 1 .. candidateCount - 1:
      let pendingValue = climbCandidates[index]
      var scanIndex = index - 1
      while scanIndex >= 0 and climbCandidates[scanIndex] > pendingValue:
        climbCandidates[scanIndex + 1] = climbCandidates[scanIndex]
        scanIndex -= 1
      climbCandidates[scanIndex + 1] = pendingValue
    var uniqueCount = 0
    for index in 0 .. candidateCount - 1:
      if uniqueCount == 0 or climbCandidates[index] != climbCandidates[uniqueCount - 1]:
        climbCandidates[uniqueCount] = climbCandidates[index]
        uniqueCount += 1
    var lowIndex = 0
    var highIndex = uniqueCount - 1
    var bestClimb = -1
    var bestTime = unreachableCost
    while lowIndex <= highIndex:
      let middleIndex = (lowIndex + highIndex) div 2
      let arrivalTime = minimumTime(climbCandidates[middleIndex], gridSize)
      if arrivalTime < timeBudget:
        bestClimb = climbCandidates[middleIndex]
        bestTime = arrivalTime
        highIndex = middleIndex - 1
      else:
        lowIndex = middleIndex + 1
    if bestClimb < 0:
      appendCharacter('N')
      appendCharacter('O')
    else:
      appendCharacter('Y')
      appendCharacter('E')
      appendCharacter('S')
      appendCharacter(' ')
      appendCharacter(':')
      appendCharacter(' ')
      appendNumber(bestClimb)
      appendCharacter(' ')
      appendNumber(timeBudget - bestTime)
  appendCharacter('\n')

flushOutput()
