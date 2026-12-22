{.push checks: off.}
{.passC: "-O3".}

const
  alphabetSize = 26
  lowerCaseBase = int('a')
  digitZeroValue = int('0')
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18

proc readAllInput(): string =
  result = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr chunkBuffer[0], bytesRead)

proc nextInt(inputData: string, inputLen: int, scanPos: var int): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - digitZeroValue)
    scanPos += 1
  return value

proc nextWordRange(
  inputData: string,
  inputLen: int,
  scanPos: var int,
  wordStart: var int,
  wordEnd: var int
): bool =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  if scanPos >= inputLen:
    return false
  wordStart = scanPos
  while scanPos < inputLen and inputData[scanPos] > ' ':
    scanPos += 1
  wordEnd = scanPos
  return true

proc initState(
  transitions: var seq[int32],
  link: var seq[int32],
  maxLen: var seq[int32],
  occCount: var seq[int32],
  bestMatch: var seq[int32],
  stateIndex: int,
  lengthValue: int32,
  linkValue: int32,
  initialOcc: int32
) =
  zeroMem(addr transitions[stateIndex * alphabetSize], alphabetSize * sizeof(int32))
  link[stateIndex] = linkValue
  maxLen[stateIndex] = lengthValue
  occCount[stateIndex] = initialOcc
  bestMatch[stateIndex] = 0

proc solveCase(
  inputData: string,
  firstStart: int,
  firstEnd: int,
  secondStart: int,
  secondEnd: int,
  targetCount: int,
  transitions: var seq[int32],
  link: var seq[int32],
  maxLen: var seq[int32],
  occCount: var seq[int32],
  bestMatch: var seq[int32],
  lenCounts: var seq[int32],
  sortedOrder: var seq[int32]
): int64 =
  let secondLen = secondEnd - secondStart
  let requiredStates = secondLen * 2 + 4
  if link.len < requiredStates:
    transitions.setLen(requiredStates * alphabetSize)
    link.setLen(requiredStates)
    maxLen.setLen(requiredStates)
    occCount.setLen(requiredStates)
    bestMatch.setLen(requiredStates)
  if lenCounts.len < secondLen + 2:
    lenCounts.setLen(secondLen + 2)

  initState(transitions, link, maxLen, occCount, bestMatch, 0, 0, -1, 0)
  var stateCount = 1
  var lastState = 0

  for pos in secondStart ..< secondEnd:
    let charCode = int(inputData[pos]) - lowerCaseBase
    let curState = stateCount
    stateCount += 1
    initState(
      transitions,
      link,
      maxLen,
      occCount,
      bestMatch,
      curState,
      maxLen[lastState] + 1,
      0,
      1
    )

    var walkState = lastState
    while walkState != -1 and transitions[walkState * alphabetSize + charCode] == 0:
      transitions[walkState * alphabetSize + charCode] = int32(curState)
      walkState = int(link[walkState])

    if walkState == -1:
      link[curState] = 0
    else:
      let nextState = int(transitions[walkState * alphabetSize + charCode])
      if maxLen[walkState] + 1 == maxLen[nextState]:
        link[curState] = int32(nextState)
      else:
        let cloneState = stateCount
        stateCount += 1
        copyMem(
          addr transitions[cloneState * alphabetSize],
          addr transitions[nextState * alphabetSize],
          alphabetSize * sizeof(int32)
        )
        link[cloneState] = link[nextState]
        maxLen[cloneState] = maxLen[walkState] + 1
        occCount[cloneState] = 0
        bestMatch[cloneState] = 0
        while walkState != -1 and transitions[walkState * alphabetSize + charCode] == int32(nextState):
          transitions[walkState * alphabetSize + charCode] = int32(cloneState)
          walkState = int(link[walkState])
        link[nextState] = int32(cloneState)
        link[curState] = int32(cloneState)

    lastState = curState

  zeroMem(addr lenCounts[0], (secondLen + 1) * sizeof(int32))
  for stateIdx in 0 ..< stateCount:
    lenCounts[int(maxLen[stateIdx])] += 1
  for lenIdx in 1 .. secondLen:
    lenCounts[lenIdx] += lenCounts[lenIdx - 1]
  if sortedOrder.len < stateCount:
    sortedOrder.setLen(stateCount)
  for stateIdx in countdown(stateCount - 1, 0):
    let stateLen = int(maxLen[stateIdx])
    lenCounts[stateLen] -= 1
    sortedOrder[int(lenCounts[stateLen])] = int32(stateIdx)

  var scanState = 0
  var matchLen = 0
  for pos in firstStart ..< firstEnd:
    let charCode = int(inputData[pos]) - lowerCaseBase
    while scanState != 0 and transitions[scanState * alphabetSize + charCode] == 0:
      scanState = int(link[scanState])
      matchLen = int(maxLen[scanState])
    let nextState = int(transitions[scanState * alphabetSize + charCode])
    if nextState != 0:
      scanState = nextState
      matchLen += 1
      if int32(matchLen) > bestMatch[scanState]:
        bestMatch[scanState] = int32(matchLen)
    else:
      scanState = 0
      matchLen = 0

  var matchCount = 0'i64
  let wantedOcc = int32(targetCount)
  for orderIdx in countdown(stateCount - 1, 1):
    let stateIdx = int(sortedOrder[orderIdx])
    let parentIdx = int(link[stateIdx])
    occCount[parentIdx] += occCount[stateIdx]
    let matched = bestMatch[stateIdx]
    if matched > 0:
      if parentIdx > 0 and maxLen[parentIdx] > bestMatch[parentIdx]:
        bestMatch[parentIdx] = maxLen[parentIdx]
      if occCount[stateIdx] == wantedOcc:
        matchCount += int64(matched - maxLen[parentIdx])

  return matchCount

proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  let caseCount = nextInt(inputData, inputLen, scanPos)

  var transitions: seq[int32] = @[]
  var link: seq[int32] = @[]
  var maxLen: seq[int32] = @[]
  var occCount: seq[int32] = @[]
  var bestMatch: seq[int32] = @[]
  var lenCounts: seq[int32] = @[]
  var sortedOrder: seq[int32] = @[]

  var outputBuffer = newStringOfCap(flushBlockBytes)
  var firstStart = 0
  var firstEnd = 0
  var secondStart = 0
  var secondEnd = 0

  for caseNum in 1 .. caseCount:
    discard nextWordRange(inputData, inputLen, scanPos, firstStart, firstEnd)
    discard nextWordRange(inputData, inputLen, scanPos, secondStart, secondEnd)
    let targetCount = nextInt(inputData, inputLen, scanPos)
    let answer = solveCase(
      inputData,
      firstStart,
      firstEnd,
      secondStart,
      secondEnd,
      targetCount,
      transitions,
      link,
      maxLen,
      occCount,
      bestMatch,
      lenCounts,
      sortedOrder
    )
    outputBuffer.add("Case #")
    outputBuffer.add($caseNum)
    outputBuffer.add(":\n")
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
