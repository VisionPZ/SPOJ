{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstRouterValue = 49
  routerKinds = 3
  maxRunAllowed = 2
  statesPerCount = routerKinds * maxRunAllowed
  maxRooms = 50
  maxCountPairs = ((maxRooms + 2) div 2) * ((maxRooms + 2) div 2)
  maxTableSlots = maxCountPairs * statesPerCount
  unreachableScore = -1

var
  dpTables: array[2, array[maxTableSlots, int]]
  rooms: array[maxRooms, int]
  inputData = ""
  outputBuffer = ""
  inputLength = 0
  scanPos = 0

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendAnswer(answerValue: int) =
  outputBuffer.add($answerValue)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc skipWhitespace() =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    inc scanPos

proc nextInt(): int =
  skipWhitespace()
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = ord(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  return parsedValue

proc readRoomString(roomCount: var int; routerTotals: var array[routerKinds, int]): bool =
  skipWhitespace()
  if scanPos >= inputLength:
    return false
  roomCount = 0
  routerTotals[0] = 0
  routerTotals[1] = 0
  routerTotals[2] = 0
  while scanPos < inputLength and ord(inputData[scanPos]) > 32:
    let routerIndex = ord(inputData[scanPos]) - firstRouterValue
    if routerIndex >= 0 and routerIndex < routerKinds and roomCount < maxRooms:
      rooms[roomCount] = routerIndex
      inc routerTotals[routerIndex]
      inc roomCount
    inc scanPos
  return true

proc clearLayer(layerIndex, filledCount: int; routerTotals: array[routerKinds, int]; secondStride: int) =
  let countZero = routerTotals[0]
  let countOne = routerTotals[1]
  let countTwo = routerTotals[2]
  let minUsedZero = max(0, filledCount - countOne - countTwo)
  let maxUsedZero = min(filledCount, countZero)
  for usedZero in minUsedZero..maxUsedZero:
    let minUsedOne = max(0, filledCount - usedZero - countTwo)
    let maxUsedOne = min(filledCount - usedZero, countOne)
    for usedOne in minUsedOne..maxUsedOne:
      let baseSlot = (usedZero * secondStride + usedOne) * statesPerCount
      for stateOffset in 0..<statesPerCount:
        dpTables[layerIndex][baseSlot + stateOffset] = unreachableScore

proc solveCase(roomCount: int; routerTotals: array[routerKinds, int]): int =
  if roomCount == 0:
    return 0
  let countZero = routerTotals[0]
  let countOne = routerTotals[1]
  let countTwo = routerTotals[2]
  let maxRouterCount = max(countZero, max(countOne, countTwo))
  let otherCount = roomCount - maxRouterCount
  if maxRouterCount > maxRunAllowed * (otherCount + 1):
    return -1
  if roomCount <= maxRunAllowed:
    return roomCount

  let secondStride = countOne + 1
  var currentLayer = 0
  var nextLayer = 1

  clearLayer(currentLayer, 1, routerTotals, secondStride)
  for startRouter in 0..<routerKinds:
    if routerTotals[startRouter] > 0:
      let usedZero = if startRouter == 0: 1 else: 0
      let usedOne = if startRouter == 1: 1 else: 0
      let stateOffset = startRouter * maxRunAllowed
      let matchGain = if startRouter == rooms[0]: 1 else: 0
      dpTables[currentLayer][(usedZero * secondStride + usedOne) * statesPerCount + stateOffset] = matchGain

  for roomIndex in 1..<roomCount:
    let nextFilled = roomIndex + 1
    clearLayer(nextLayer, nextFilled, routerTotals, secondStride)
    let originalRouter = rooms[roomIndex]
    let minUsedZero = max(0, roomIndex - countOne - countTwo)
    let maxUsedZero = min(roomIndex, countZero)
    for usedZero in minUsedZero..maxUsedZero:
      let minUsedOne = max(0, roomIndex - usedZero - countTwo)
      let maxUsedOne = min(roomIndex - usedZero, countOne)
      for usedOne in minUsedOne..maxUsedOne:
        let usedTwo = roomIndex - usedZero - usedOne
        let baseSlot = (usedZero * secondStride + usedOne) * statesPerCount
        for lastRouter in 0..<routerKinds:
          for runIndex in 0..<maxRunAllowed:
            let currentScore = dpTables[currentLayer][baseSlot + lastRouter * maxRunAllowed + runIndex]
            if currentScore == unreachableScore:
              continue
            for nextRouter in 0..<routerKinds:
              var canUse = false
              if nextRouter == 0:
                canUse = usedZero < countZero
              elif nextRouter == 1:
                canUse = usedOne < countOne
              else:
                canUse = usedTwo < countTwo
              if not canUse:
                continue
              var nextRunIndex = 0
              if nextRouter == lastRouter:
                if runIndex == maxRunAllowed - 1:
                  continue
                nextRunIndex = runIndex + 1
              let nextUsedZero = usedZero + (if nextRouter == 0: 1 else: 0)
              let nextUsedOne = usedOne + (if nextRouter == 1: 1 else: 0)
              let candidateScore = currentScore + (if nextRouter == originalRouter: 1 else: 0)
              let targetSlot = (nextUsedZero * secondStride + nextUsedOne) * statesPerCount + nextRouter * maxRunAllowed + nextRunIndex
              if candidateScore > dpTables[nextLayer][targetSlot]:
                dpTables[nextLayer][targetSlot] = candidateScore
    let previousLayer = currentLayer
    currentLayer = nextLayer
    nextLayer = previousLayer

  let finalBaseSlot = (countZero * secondStride + countOne) * statesPerCount
  var bestUnchanged = unreachableScore
  for stateOffset in 0..<statesPerCount:
    if dpTables[currentLayer][finalBaseSlot + stateOffset] > bestUnchanged:
      bestUnchanged = dpTables[currentLayer][finalBaseSlot + stateOffset]
  return bestUnchanged

proc main() =
  var lineText = ""
  while readLine(stdin, lineText):
    inputData.add(lineText)
    inputData.add('\n')
  inputLength = inputData.len
  if inputLength == 0:
    return
  let caseCount = nextInt()
  var roomCount = 0
  var routerTotals: array[routerKinds, int]
  for caseIndex in 0..<caseCount:
    if not readRoomString(roomCount, routerTotals):
      break
    appendAnswer(solveCase(roomCount, routerTotals))
  flushOutput()

main()
