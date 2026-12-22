{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  spaceCharValue = 32
  firstDigitValue = 48
  safeWindowChar = '-'
  noEscapeValue = -1

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunkBuffer: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + bytesRead)
    copyMem(addr result[oldLength], addr chunkBuffer[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= spaceCharValue:
    scanPos.inc
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    scanPos.inc
  return parsedValue

proc nextWallStart(inputData: string, scanPos: var int, wallLength: int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= spaceCharValue:
    scanPos.inc
  result = scanPos
  scanPos = scanPos + wallLength

proc solveCase(
  inputData: string,
  leftWallStart: int,
  rightWallStart: int,
  buildingHeight: int,
  jumpStep: int,
  currentStamp: int,
  visitedStamp: var seq[int],
  queueState: var seq[int],
  queueStep: var seq[int]
): int =
  let stateCapacity = buildingHeight shl 1
  if visitedStamp.len < stateCapacity:
    visitedStamp.setLen(stateCapacity)
    queueState.setLen(stateCapacity)
    queueStep.setLen(stateCapacity)
  var headIndex = 0
  var tailIndex = 1
  visitedStamp[0] = currentStamp
  queueState[0] = 0
  queueStep[0] = 0
  while headIndex < tailIndex:
    let packedState = queueState[headIndex]
    let currentStep = queueStep[headIndex]
    headIndex.inc
    let floorIndex = packedState shr 1
    let buildingSide = packedState and 1
    let nextStep = currentStep + 1
    let riseFloor = floorIndex + 1
    if riseFloor >= buildingHeight:
      return nextStep
    let ownWallStart = if buildingSide == 0: leftWallStart else: rightWallStart
    if inputData[ownWallStart + riseFloor] == safeWindowChar:
      let riseState = (riseFloor shl 1) or buildingSide
      if visitedStamp[riseState] != currentStamp:
        visitedStamp[riseState] = currentStamp
        queueState[tailIndex] = riseState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
    let slideFloor = floorIndex - 1
    if slideFloor >= nextStep and inputData[ownWallStart + slideFloor] == safeWindowChar:
      let slideState = (slideFloor shl 1) or buildingSide
      if visitedStamp[slideState] != currentStamp:
        visitedStamp[slideState] = currentStamp
        queueState[tailIndex] = slideState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
    let jumpFloor = floorIndex + jumpStep
    if jumpFloor >= buildingHeight:
      return nextStep
    let otherSide = buildingSide xor 1
    let otherWallStart = if otherSide == 0: leftWallStart else: rightWallStart
    if inputData[otherWallStart + jumpFloor] == safeWindowChar:
      let jumpState = (jumpFloor shl 1) or otherSide
      if visitedStamp[jumpState] != currentStamp:
        visitedStamp[jumpState] = currentStamp
        queueState[tailIndex] = jumpState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
  return noEscapeValue

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var visitedStamp: seq[int] = @[]
  var queueState: seq[int] = @[]
  var queueStep: seq[int] = @[]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var currentStamp = 0
  for caseIndex in 0 ..< testCount:
    currentStamp.inc
    let buildingHeight = nextInt(inputData, scanPos)
    let jumpStep = nextInt(inputData, scanPos)
    let leftWallStart = nextWallStart(inputData, scanPos, buildingHeight)
    let rightWallStart = nextWallStart(inputData, scanPos, buildingHeight)
    let escapeSteps = solveCase(
      inputData,
      leftWallStart,
      rightWallStart,
      buildingHeight,
      jumpStep,
      currentStamp,
      visitedStamp,
      queueState,
      queueStep
    )
    if escapeSteps == noEscapeValue:
      outputBuffer.add("NO\n")
    else:
      outputBuffer.add($escapeSteps)
      outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
