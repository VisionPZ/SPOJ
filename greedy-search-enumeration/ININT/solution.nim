{.push checks: off.}
{.passC: "-O3".}

const solutionModulus = 1000000007
const infinity = 1000000000
const flushBlockBytes = 1 shl 17
const maskCount = 512
const macroStates = 9
const maxLevel = 9

var levelDistances = newSeq[int32]((maxLevel + 1) * maskCount * macroStates * macroStates)
var levelWays = newSeq[int32]((maxLevel + 1) * maskCount * macroStates * macroStates)

proc macroIndex(level, mask, startDigit, finishDigit: int): int =
  ((level * maskCount + mask) * macroStates + startDigit) * macroStates + finishDigit

proc fillLevelOne() =
  for digitMask in 0 .. maskCount - 1:
    for startDigit in 0 .. macroStates - 1:
      var localDistance: array[10, int32]
      var localWays: array[10, int32]
      var crossDistance: array[macroStates, int32]
      var crossWays: array[macroStates, int32]
      for index in 0 .. 9:
        localDistance[index] = int32(infinity)
        localWays[index] = 0
      for index in 0 .. macroStates - 1:
        crossDistance[index] = int32(infinity)
        crossWays[index] = 0
      localDistance[startDigit] = 0
      localWays[startDigit] = 1
      for number in startDigit .. 9:
        if localDistance[number] == int32(infinity):
          continue
        let currentDistance = localDistance[number]
        let currentWays = localWays[number]
        var digitSet = digitMask
        if number > 0:
          digitSet = digitSet or (1 shl (number - 1))
        for digit in 1 .. 9:
          if (digitSet and (1 shl (digit - 1))) == 0:
            continue
          let reached = number + digit
          if reached <= 9:
            if currentDistance + 1 < localDistance[reached]:
              localDistance[reached] = currentDistance + 1
              localWays[reached] = currentWays
            elif currentDistance + 1 == localDistance[reached]:
              localWays[reached] = int32((int64(localWays[reached]) + int64(currentWays)) mod int64(solutionModulus))
          else:
            let finishDigit = reached - 10
            if finishDigit >= 0 and finishDigit < macroStates:
              if currentDistance + 1 < crossDistance[finishDigit]:
                crossDistance[finishDigit] = currentDistance + 1
                crossWays[finishDigit] = currentWays
              elif currentDistance + 1 == crossDistance[finishDigit]:
                crossWays[finishDigit] = int32((int64(crossWays[finishDigit]) + int64(currentWays)) mod int64(solutionModulus))
      for finishDigit in 0 .. macroStates - 1:
        let target = macroIndex(1, digitMask, startDigit, finishDigit)
        levelDistances[target] = crossDistance[finishDigit]
        levelWays[target] = crossWays[finishDigit]

proc fillHigherLevels() =
  for level in 2 .. maxLevel:
    for digitMask in 0 .. maskCount - 1:
      for startDigit in 0 .. macroStates - 1:
        var pendingDistance: array[macroStates, int32]
        var pendingWays: array[macroStates, int32]
        for index in 0 .. macroStates - 1:
          pendingDistance[index] = int32(infinity)
          pendingWays[index] = 0
        pendingDistance[startDigit] = 0
        pendingWays[startDigit] = 1
        for blockDigit in 0 .. 9:
          var innerMask = digitMask
          if blockDigit > 0:
            innerMask = innerMask or (1 shl (blockDigit - 1))
          var nextDistance: array[macroStates, int32]
          var nextWays: array[macroStates, int32]
          for index in 0 .. macroStates - 1:
            nextDistance[index] = int32(infinity)
            nextWays[index] = 0
          for startIndex in 0 .. macroStates - 1:
            let startWays = pendingWays[startIndex]
            if startWays == 0:
              continue
            let startDistance = pendingDistance[startIndex]
            let rowBase = macroIndex(level - 1, innerMask, startIndex, 0)
            for finishIndex in 0 .. macroStates - 1:
              let finishWays = levelWays[rowBase + finishIndex]
              if finishWays == 0:
                continue
              let reachedDistance = startDistance + levelDistances[rowBase + finishIndex]
              let reachedWays = int32((int64(startWays) * int64(finishWays)) mod int64(solutionModulus))
              if reachedDistance < nextDistance[finishIndex]:
                nextDistance[finishIndex] = reachedDistance
                nextWays[finishIndex] = reachedWays
              elif reachedDistance == nextDistance[finishIndex]:
                nextWays[finishIndex] = int32((int64(nextWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
          pendingDistance = nextDistance
          pendingWays = nextWays
        for finishDigit in 0 .. macroStates - 1:
          let target = macroIndex(level, digitMask, startDigit, finishDigit)
          levelDistances[target] = pendingDistance[finishDigit]
          levelWays[target] = pendingWays[finishDigit]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPosition = 0

proc nextInteger(data: string, position: var int): int =
  while position < data.len and (data[position] < '0' or data[position] > '9'):
    position += 1
  var value = 0
  while position < data.len and data[position] >= '0' and data[position] <= '9':
    value = value * 10 + int(data[position]) - 48
    position += 1
  return value

var queries = newSeq[int](0)
while true:
  while scanPosition < inputData.len and (inputData[scanPosition] < '0' or inputData[scanPosition] > '9'):
    scanPosition += 1
  if scanPosition >= inputData.len:
    break
  queries.add nextInteger(inputData, scanPosition)

fillLevelOne()
fillHigherLevels()

var queryDigits: array[12, int]
var currentDistance: array[10, int32]
var currentWays: array[10, int32]
var nextDistance: array[10, int32]
var nextWays: array[10, int32]

proc answerQuery(queryValue: int): tuple[distance: int32, ways: int32] =
  var digitCount = 0
  var remaining = queryValue
  while remaining > 0:
    queryDigits[digitCount] = remaining mod 10
    remaining = remaining div 10
    digitCount += 1
  var orderedDigits: array[12, int]
  for index in 0 .. digitCount - 1:
    orderedDigits[index] = queryDigits[digitCount - 1 - index]
  for index in 0 .. 9:
    currentDistance[index] = int32(infinity)
    currentWays[index] = 0
  currentDistance[1] = 0
  currentWays[1] = 1
  var prefixMask = 0
  for position in 0 .. digitCount - 2:
    let currentDigit = orderedDigits[position]
    let level = digitCount - 1 - position
    for blockDigit in 0 .. currentDigit - 1:
      var innerMask = prefixMask
      if blockDigit > 0:
        innerMask = innerMask or (1 shl (blockDigit - 1))
      for index in 0 .. 9:
        nextDistance[index] = int32(infinity)
        nextWays[index] = 0
      for startIndex in 0 .. macroStates - 1:
        let startWays = currentWays[startIndex]
        if startWays == 0:
          continue
        let startDistance = currentDistance[startIndex]
        let rowBase = macroIndex(level, innerMask, startIndex, 0)
        for finishIndex in 0 .. macroStates - 1:
          let finishWays = levelWays[rowBase + finishIndex]
          if finishWays == 0:
            continue
          let reachedDistance = startDistance + levelDistances[rowBase + finishIndex]
          let reachedWays = int32((int64(startWays) * int64(finishWays)) mod int64(solutionModulus))
          if reachedDistance < nextDistance[finishIndex]:
            nextDistance[finishIndex] = reachedDistance
            nextWays[finishIndex] = reachedWays
          elif reachedDistance == nextDistance[finishIndex]:
            nextWays[finishIndex] = int32((int64(nextWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
      for index in 0 .. 9:
        currentDistance[index] = nextDistance[index]
        currentWays[index] = nextWays[index]
    if currentDigit > 0:
      prefixMask = prefixMask or (1 shl (currentDigit - 1))
  let lastDigit = orderedDigits[digitCount - 1]
  for startIndex in 0 .. macroStates - 1:
    if currentWays[startIndex] == 0:
      continue
    var digitSet = prefixMask
    if startIndex > 0:
      digitSet = digitSet or (1 shl (startIndex - 1))
    for finishIndex in startIndex + 1 .. 9:
      if (digitSet and (1 shl (finishIndex - startIndex - 1))) == 0:
        continue
      let reachedDistance = currentDistance[startIndex] + 1
      let reachedWays = currentWays[startIndex]
      if reachedDistance < currentDistance[finishIndex]:
        currentDistance[finishIndex] = reachedDistance
        currentWays[finishIndex] = reachedWays
      elif reachedDistance == currentDistance[finishIndex]:
        currentWays[finishIndex] = int32((int64(currentWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
  return (currentDistance[lastDigit], currentWays[lastDigit])

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for queryValue in queries:
  let answer = answerQuery(queryValue)
  if answer.ways == 0:
    appendOutput("IMPOSSIBLE")
  else:
    appendOutput($answer.distance & " " & $answer.ways)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
