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

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let gridSize = nextInt(inputData, scanPos)
  let timeBudget = nextInt(inputData, scanPos)
  var buildingHeights = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    buildingHeights[rowIndex] = newSeq[int](gridSize)
    for colIndex in 0 .. gridSize - 1:
      buildingHeights[rowIndex][colIndex] = nextInt(inputData, scanPos)
  var climbLimits = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    climbLimits[rowIndex] = newSeq[int](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      if rowIndex == 0 and colIndex == 0:
        climbLimits[rowIndex][colIndex] = 0
      else:
        var bestClimb = unreachableCost
        if rowIndex > 0:
          var stepSize = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex - 1][colIndex]
          if stepSize < 0:
            stepSize = -stepSize
          var candidate = climbLimits[rowIndex - 1][colIndex]
          if stepSize > candidate:
            candidate = stepSize
          if candidate < bestClimb:
            bestClimb = candidate
        if colIndex > 0:
          var stepSize = buildingHeights[rowIndex][colIndex] - buildingHeights[rowIndex][colIndex - 1]
          if stepSize < 0:
            stepSize = -stepSize
          var candidate = climbLimits[rowIndex][colIndex - 1]
          if stepSize > candidate:
            candidate = stepSize
          if candidate < bestClimb:
            bestClimb = candidate
        climbLimits[rowIndex][colIndex] = bestClimb
  var worstClimb = climbLimits[gridSize - 1][gridSize - 1]
  if buildingHeights[0][0] > worstClimb:
    worstClimb = buildingHeights[0][0]
  var shortestTimes = newSeq[seq[int]](gridSize)
  for rowIndex in 0 .. gridSize - 1:
    shortestTimes[rowIndex] = newSeq[int](gridSize)
    for colIndex in 0 .. gridSize - 1:
      shortestTimes[rowIndex][colIndex] = unreachableCost
  shortestTimes[0][0] = 0
  for rowIndex in 0 .. gridSize - 1:
    for colIndex in 0 .. gridSize - 1:
      let spentTime = shortestTimes[rowIndex][colIndex]
      if spentTime == unreachableCost:
        continue
      for successor in 0 .. 1:
        var nextRow = rowIndex
        var nextCol = colIndex
        if successor == 0:
          nextRow += 1
        else:
          nextCol += 1
        if nextRow >= gridSize or nextCol >= gridSize:
          continue
        var stepSize = buildingHeights[nextRow][nextCol] - buildingHeights[rowIndex][colIndex]
        if stepSize < 0:
          stepSize = -stepSize
        if stepSize > worstClimb:
          continue
        let candidate = spentTime + stepSize
        if candidate < shortestTimes[nextRow][nextCol]:
          shortestTimes[nextRow][nextCol] = candidate
  let travelTime = buildingHeights[0][0] + shortestTimes[gridSize - 1][gridSize - 1]
  if travelTime >= timeBudget:
    appendOutput("NO")
  else:
    appendOutput("YES : " & $worstClimb & " " & $(timeBudget - travelTime))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
