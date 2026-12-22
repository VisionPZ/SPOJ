{.push checks: off.}
{.passC: "-O3".}

const alphabetSize = 26
const firstLetterValue = 97
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextLowerWord(inputData: string, scanPos: var int, wordStart: var int, wordEnd: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < 'a' or inputData[scanPos] > 'z'):
    inc(scanPos)
  if scanPos >= totalLen:
    return false
  wordStart = scanPos
  while scanPos < totalLen and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    inc(scanPos)
  wordEnd = scanPos
  return true

proc maxImportance(inputData: string, wordStart: int, wordEnd: int): int64 =
  let textLen = wordEnd - wordStart
  if textLen <= 0:
    return 0'i64
  let stateCap = textLen * 2 + 2
  var transitions = newSeq[int32](stateCap * alphabetSize)
  var maxLength = newSeq[int32](stateCap)
  var suffixLink = newSeq[int32](stateCap)
  var occurrenceCount = newSeq[int32](stateCap)
  suffixLink[0] = -1'i32
  var stateCount = 1
  var lastState = 0
  for pos in wordStart ..< wordEnd:
    let letterIdx = int(inputData[pos]) - firstLetterValue
    let currentState = stateCount
    inc(stateCount)
    maxLength[currentState] = maxLength[lastState] + 1'i32
    occurrenceCount[currentState] = 1'i32
    var parentState = lastState
    while parentState != -1 and transitions[parentState * alphabetSize + letterIdx] == 0'i32:
      transitions[parentState * alphabetSize + letterIdx] = int32(currentState)
      parentState = int(suffixLink[parentState])
    if parentState == -1:
      suffixLink[currentState] = 0'i32
    else:
      let targetState = int(transitions[parentState * alphabetSize + letterIdx])
      if maxLength[parentState] + 1'i32 == maxLength[targetState]:
        suffixLink[currentState] = int32(targetState)
      else:
        let cloneState = stateCount
        inc(stateCount)
        maxLength[cloneState] = maxLength[parentState] + 1'i32
        let cloneOffset = cloneState * alphabetSize
        let targetOffset = targetState * alphabetSize
        copyMem(addr transitions[cloneOffset], addr transitions[targetOffset], alphabetSize * sizeof(int32))
        suffixLink[cloneState] = suffixLink[targetState]
        while parentState != -1 and transitions[parentState * alphabetSize + letterIdx] == int32(targetState):
          transitions[parentState * alphabetSize + letterIdx] = int32(cloneState)
          parentState = int(suffixLink[parentState])
        suffixLink[targetState] = int32(cloneState)
        suffixLink[currentState] = int32(cloneState)
    lastState = currentState
  var lengthBucket = newSeq[int32](textLen + 1)
  for stateIdx in 0 ..< stateCount:
    inc(lengthBucket[int(maxLength[stateIdx])])
  for lenIdx in 1 .. textLen:
    lengthBucket[lenIdx] = lengthBucket[lenIdx] + lengthBucket[lenIdx - 1]
  var orderStates = newSeq[int32](stateCount)
  for stateIdx in countdown(stateCount - 1, 0):
    let stateLen = int(maxLength[stateIdx])
    dec(lengthBucket[stateLen])
    orderStates[int(lengthBucket[stateLen])] = int32(stateIdx)
  var bestScore = 0'i64
  for orderIdx in countdown(stateCount - 1, 1):
    let stateIdx = int(orderStates[orderIdx])
    let score = int64(maxLength[stateIdx]) * int64(occurrenceCount[stateIdx])
    if score > bestScore:
      bestScore = score
    let linkState = int(suffixLink[stateIdx])
    occurrenceCount[linkState] = occurrenceCount[linkState] + occurrenceCount[stateIdx]
  return bestScore

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var wordStart = 0
  var wordEnd = 0
  var bestScore = 0'i64
  if nextLowerWord(inputData, scanPos, wordStart, wordEnd):
    bestScore = maxImportance(inputData, wordStart, wordEnd)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestScore)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
