{.push checks: off.}
{.passC: "-O3".}

const modValue: int32 = 1000000007
const maxCols = 10
const maxStates = 1 shl maxCols
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

type AnswerPair = tuple[maxPatterns: int32, wayCount: int32]

var bestIdle: array[maxStates, int32]
var waysIdle: array[maxStates, int32]
var bestLive: array[maxStates, int32]
var waysLive: array[maxStates, int32]

template mergeState(destBest, destWays: var int32, srcBest, srcWays: int32) =
  if srcBest > destBest:
    destBest = srcBest
    destWays = srcWays
  elif srcBest == destBest and srcBest >= 0:
    var sumWays = destWays + srcWays
    if sumWays >= modValue:
      sumWays -= modValue
    destWays = sumWays

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc readGrid(inputData: string, scanPos: var int, cellCount: int, gridCells: var string) =
  gridCells.setLen(cellCount)
  let inputLength = inputData.len
  var cellIndex = 0
  while cellIndex < cellCount and scanPos < inputLength:
    let cellChar = inputData[scanPos]
    inc scanPos
    if cellChar == '0' or cellChar == '1' or cellChar == '?':
      gridCells[cellIndex] = cellChar
      inc cellIndex

proc countPowersOfTwo(cellCount: int, gridCells: string): AnswerPair =
  var totalWays: int32 = 1
  for cellIndex in 0 ..< cellCount:
    if gridCells[cellIndex] == '?':
      totalWays += totalWays
      if totalWays >= modValue:
        totalWays -= modValue
  result = (0'i32, totalWays)

proc initFirstRow(colCount, stateCount: int, gridCells: string) =
  var fixedMask = 0
  var fixedBits = 0
  for colIndex in 0 ..< colCount:
    let cellChar = gridCells[colIndex]
    if cellChar != '?':
      let colBit = 1 shl colIndex
      fixedMask = fixedMask or colBit
      if cellChar == '1':
        fixedBits = fixedBits or colBit
  for profile in 0 ..< stateCount:
    if (profile and fixedMask) == fixedBits:
      bestIdle[profile] = 0
      waysIdle[profile] = 1
    else:
      bestIdle[profile] = -1
      waysIdle[profile] = 0
    bestLive[profile] = -1
    waysLive[profile] = 0

proc stepFirstColumn(stateCount: int, cellChar: char) =
  if cellChar == '0':
    var profileZero = 0
    while profileZero < stateCount:
      let profileOne = profileZero or 1
      bestLive[profileZero] = bestIdle[profileOne]
      waysLive[profileZero] = waysIdle[profileOne]
      bestIdle[profileOne] = -1
      waysIdle[profileOne] = 0
      bestLive[profileOne] = -1
      waysLive[profileOne] = 0
      profileZero += 2
  elif cellChar == '1':
    var profileZero = 0
    while profileZero < stateCount:
      let profileOne = profileZero or 1
      var mergedBest = bestIdle[profileZero]
      var mergedWays = waysIdle[profileZero]
      mergeState(mergedBest, mergedWays, bestIdle[profileOne], waysIdle[profileOne])
      bestIdle[profileOne] = mergedBest
      waysIdle[profileOne] = mergedWays
      bestLive[profileOne] = -1
      waysLive[profileOne] = 0
      bestIdle[profileZero] = -1
      waysIdle[profileZero] = 0
      bestLive[profileZero] = -1
      waysLive[profileZero] = 0
      profileZero += 2
  else:
    var profileZero = 0
    while profileZero < stateCount:
      let profileOne = profileZero or 1
      let idleBestZero = bestIdle[profileZero]
      let idleWaysZero = waysIdle[profileZero]
      let idleBestOne = bestIdle[profileOne]
      let idleWaysOne = waysIdle[profileOne]
      bestLive[profileZero] = idleBestOne
      waysLive[profileZero] = idleWaysOne
      var mergedBest = idleBestZero
      var mergedWays = idleWaysZero
      mergeState(mergedBest, mergedWays, idleBestOne, idleWaysOne)
      bestIdle[profileOne] = mergedBest
      waysIdle[profileOne] = mergedWays
      bestLive[profileOne] = -1
      waysLive[profileOne] = 0
      profileZero += 2

proc updatePairPrevZero(profileZero, profileOne: int, allowZero, allowOne: bool) {.inline.} =
  let idleBestZero = bestIdle[profileZero]
  let idleWaysZero = waysIdle[profileZero]
  let idleBestOne = bestIdle[profileOne]
  let idleWaysOne = waysIdle[profileOne]
  let liveBestZero = bestLive[profileZero]
  let liveWaysZero = waysLive[profileZero]
  let liveBestOne = bestLive[profileOne]
  let liveWaysOne = waysLive[profileOne]
  if allowZero:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    var nextLiveBest = idleBestOne
    var nextLiveWays = idleWaysOne
    mergeState(nextLiveBest, nextLiveWays, liveBestOne, liveWaysOne)
    bestIdle[profileZero] = nextIdleBest
    waysIdle[profileZero] = nextIdleWays
    bestLive[profileZero] = nextLiveBest
    waysLive[profileZero] = nextLiveWays
  else:
    bestIdle[profileZero] = -1
    waysIdle[profileZero] = 0
    bestLive[profileZero] = -1
    waysLive[profileZero] = 0
  if allowOne:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, idleBestOne, idleWaysOne)
    mergeState(nextIdleBest, nextIdleWays, liveBestOne, liveWaysOne)
    bestIdle[profileOne] = nextIdleBest
    waysIdle[profileOne] = nextIdleWays
    bestLive[profileOne] = liveBestZero
    waysLive[profileOne] = liveWaysZero
  else:
    bestIdle[profileOne] = -1
    waysIdle[profileOne] = 0
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0

proc updatePairPrevOne(profileZero, profileOne: int, allowZero, allowOne: bool, patternGain: int32) {.inline.} =
  let idleBestZero = bestIdle[profileZero]
  let idleWaysZero = waysIdle[profileZero]
  let idleBestOne = bestIdle[profileOne]
  let idleWaysOne = waysIdle[profileOne]
  let liveBestZero = bestLive[profileZero]
  let liveWaysZero = waysLive[profileZero]
  let liveBestOne = bestLive[profileOne]
  let liveWaysOne = waysLive[profileOne]
  if allowZero:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    var nextLiveBest = idleBestOne
    var nextLiveWays = idleWaysOne
    if liveBestOne >= 0:
      mergeState(nextLiveBest, nextLiveWays, liveBestOne + patternGain, liveWaysOne)
    bestIdle[profileZero] = nextIdleBest
    waysIdle[profileZero] = nextIdleWays
    bestLive[profileZero] = nextLiveBest
    waysLive[profileZero] = nextLiveWays
  else:
    bestIdle[profileZero] = -1
    waysIdle[profileZero] = 0
    bestLive[profileZero] = -1
    waysLive[profileZero] = 0
  if allowOne:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, idleBestOne, idleWaysOne)
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    mergeState(nextIdleBest, nextIdleWays, liveBestOne, liveWaysOne)
    bestIdle[profileOne] = nextIdleBest
    waysIdle[profileOne] = nextIdleWays
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0
  else:
    bestIdle[profileOne] = -1
    waysIdle[profileOne] = 0
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0

proc stepColumn(colIndex, stateCount: int, cellChar: char) =
  let colBit = 1 shl colIndex
  let prevBit = colBit shr 1
  let blockStep = colBit shl 1
  let allowZero = cellChar != '1'
  let allowOne = cellChar != '0'
  let patternGain: int32 = if colIndex >= 2: 1 else: 0
  var blockStart = 0
  while blockStart < stateCount:
    for pairOffset in 0 ..< prevBit:
      let profileZero = blockStart or pairOffset
      updatePairPrevZero(profileZero, profileZero or colBit, allowZero, allowOne)
    for pairOffset in prevBit ..< colBit:
      let profileZero = blockStart or pairOffset
      updatePairPrevOne(profileZero, profileZero or colBit, allowZero, allowOne, patternGain)
    blockStart += blockStep

proc solveGrid(rowCount, colCount: int, gridCells: string): AnswerPair =
  let cellCount = rowCount * colCount
  if rowCount < 2 or colCount < 3:
    return countPowersOfTwo(cellCount, gridCells)
  let stateCount = 1 shl colCount
  initFirstRow(colCount, stateCount, gridCells)
  var rowOffset = colCount
  for rowIndex in 1 ..< rowCount:
    stepFirstColumn(stateCount, gridCells[rowOffset])
    for colIndex in 1 ..< colCount:
      stepColumn(colIndex, stateCount, gridCells[rowOffset + colIndex])
    for profile in 0 ..< stateCount:
      let liveBest = bestLive[profile]
      if liveBest >= 0:
        mergeState(bestIdle[profile], waysIdle[profile], liveBest, waysLive[profile])
        bestLive[profile] = -1
        waysLive[profile] = 0
    rowOffset += colCount
  var finalBest: int32 = -1
  var finalWays: int32 = 0
  for profile in 0 ..< stateCount:
    mergeState(finalBest, finalWays, bestIdle[profile], waysIdle[profile])
  result = (finalBest, finalWays)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var rowCount = 0
  var colCount = 0
  var gridCells = newStringOfCap(10000)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while readNextInt(inputData, scanPos, rowCount):
    if not readNextInt(inputData, scanPos, colCount):
      break
    let cellCount = rowCount * colCount
    readGrid(inputData, scanPos, cellCount, gridCells)
    let answer = solveGrid(rowCount, colCount, gridCells)
    outputBuffer.add $answer.maxPatterns
    outputBuffer.add ' '
    outputBuffer.add $answer.wayCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
