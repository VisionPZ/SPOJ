{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const alphabetSize = 10

var stateCount = 1
var samTrans: seq[int32]
var stChild: seq[int32]
var stLen: seq[int32]
var stLink: seq[int32]
var minStart: seq[int32]
var leafOf: seq[int32]
var chainHead: seq[int32]
var tin: seq[int32]
var prefixWeight: seq[int64]
var bitSlope: seq[int64]
var bitConst: seq[int64]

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

proc readNextDigitToken(inputData: string, scanPos: var int, tokStart: var int, tokEnd: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  tokStart = scanPos
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    inc scanPos
  tokEnd = scanPos
  result = true

proc buildSuffixAutomaton(textDigits: seq[uint8], textLen: int) =
  let maxStates = 2 * textLen + 2
  samTrans = newSeq[int32](maxStates * alphabetSize)
  stLen = newSeq[int32](maxStates)
  stLink = newSeq[int32](maxStates)
  leafOf = newSeq[int32](textLen)
  stateCount = 1
  var lastState = 0
  stLen[0] = 0
  stLink[0] = -1
  for stepIdx in 0 ..< textLen:
    let textPos = textLen - 1 - stepIdx
    let digitVal = int(textDigits[textPos])
    let curState = stateCount
    inc stateCount
    stLen[curState] = stLen[lastState] + 1
    var walkState = lastState
    while walkState != -1 and samTrans[walkState * alphabetSize + digitVal] == 0:
      samTrans[walkState * alphabetSize + digitVal] = int32(curState)
      walkState = int(stLink[walkState])
    if walkState == -1:
      stLink[curState] = 0
    else:
      let targetState = int(samTrans[walkState * alphabetSize + digitVal])
      if stLen[walkState] + 1 == stLen[targetState]:
        stLink[curState] = int32(targetState)
      else:
        let cloneState = stateCount
        inc stateCount
        stLen[cloneState] = stLen[walkState] + 1
        stLink[cloneState] = stLink[targetState]
        let cloneBase = cloneState * alphabetSize
        let targetBase = targetState * alphabetSize
        for d in 0 ..< alphabetSize:
          samTrans[cloneBase + d] = samTrans[targetBase + d]
        while walkState != -1 and samTrans[walkState * alphabetSize + digitVal] == int32(targetState):
          samTrans[walkState * alphabetSize + digitVal] = int32(cloneState)
          walkState = int(stLink[walkState])
        stLink[targetState] = int32(cloneState)
        stLink[curState] = int32(cloneState)
    leafOf[textPos] = int32(curState)
    lastState = curState
  samTrans.setLen(0)

proc buildSuffixTreeAndHld(textDigits: seq[uint8], textLen: int) =
  var lenCounts = newSeq[int32](textLen + 1)
  for stateIdx in 0 ..< stateCount:
    inc lenCounts[int(stLen[stateIdx])]
  for lengthVal in 1 .. textLen:
    lenCounts[lengthVal] += lenCounts[lengthVal - 1]
  var topoOrder = newSeq[int32](stateCount)
  for stateIdx in countdown(stateCount - 1, 0):
    let lengthVal = int(stLen[stateIdx])
    dec lenCounts[lengthVal]
    topoOrder[int(lenCounts[lengthVal])] = int32(stateIdx)

  minStart = newSeq[int32](stateCount)
  for stateIdx in 0 ..< stateCount:
    minStart[stateIdx] = int32(textLen)
  for textPos in 0 ..< textLen:
    let lf = int(leafOf[textPos])
    if int32(textPos) < minStart[lf]:
      minStart[lf] = int32(textPos)

  var subSize = newSeq[int32](stateCount)
  var heavyChild = newSeq[int32](stateCount)
  for stateIdx in 0 ..< stateCount:
    subSize[stateIdx] = 1
    heavyChild[stateIdx] = -1

  var heavySize = newSeq[int32](stateCount)
  var firstChild = newSeq[int32](stateCount)
  var nextSibling = newSeq[int32](stateCount)
  for stateIdx in 0 ..< stateCount:
    firstChild[stateIdx] = -1
    nextSibling[stateIdx] = -1

  stChild = newSeq[int32](stateCount * alphabetSize)
  for orderIdx in countdown(stateCount - 1, 1):
    let nodeIdx = int(topoOrder[orderIdx])
    let parentIdx = int(stLink[nodeIdx])
    if minStart[nodeIdx] < minStart[parentIdx]:
      minStart[parentIdx] = minStart[nodeIdx]
    subSize[parentIdx] += subSize[nodeIdx]
    if subSize[nodeIdx] > heavySize[parentIdx]:
      heavySize[parentIdx] = subSize[nodeIdx]
      heavyChild[parentIdx] = int32(nodeIdx)
    nextSibling[nodeIdx] = firstChild[parentIdx]
    firstChild[parentIdx] = int32(nodeIdx)
    let firstEdgeDigit = int(textDigits[int(minStart[nodeIdx]) + int(stLen[parentIdx])])
    stChild[parentIdx * alphabetSize + firstEdgeDigit] = int32(nodeIdx)

  chainHead = newSeq[int32](stateCount)
  tin = newSeq[int32](stateCount)
  prefixWeight = newSeq[int64](stateCount + 1)
  var dfsStack = newSeq[int32](stateCount)
  var stackTop = 1
  dfsStack[0] = 0
  var timer = 0
  while stackTop > 0:
    dec stackTop
    let nodeIdx = int(dfsStack[stackTop])
    inc timer
    tin[nodeIdx] = int32(timer)
    if nodeIdx == 0:
      chainHead[nodeIdx] = 0
      prefixWeight[timer] = 0
    else:
      let parentIdx = int(stLink[nodeIdx])
      if heavyChild[parentIdx] == int32(nodeIdx):
        chainHead[nodeIdx] = chainHead[parentIdx]
      else:
        chainHead[nodeIdx] = int32(nodeIdx)
      prefixWeight[timer] = prefixWeight[timer - 1] + int64(stLen[nodeIdx] - stLen[parentIdx])
    let hChild = int(heavyChild[nodeIdx])
    var childIdx = int(firstChild[nodeIdx])
    while childIdx != -1:
      if childIdx != hChild:
        dfsStack[stackTop] = int32(childIdx)
        inc stackTop
      childIdx = int(nextSibling[childIdx])
    if hChild != -1:
      dfsStack[stackTop] = int32(hChild)
      inc stackTop

  bitSlope = newSeq[int64](stateCount + 2)
  bitConst = newSeq[int64](stateCount + 2)

proc bitAdd(bit: var seq[int64], startIndex: int, deltaValue: int64, maxIndex: int) {.inline.} =
  var treeIdx = startIndex
  while treeIdx <= maxIndex:
    bit[treeIdx] += deltaValue
    treeIdx += treeIdx and -treeIdx

proc bitSum(bit: seq[int64], endIndex: int): int64 {.inline.} =
  var accumulator: int64 = 0
  var treeIdx = endIndex
  while treeIdx > 0:
    accumulator += bit[treeIdx]
    treeIdx -= treeIdx and -treeIdx
  result = accumulator

proc rangeAddOne(leftIdx, rightIdx: int) {.inline.} =
  bitAdd(bitSlope, leftIdx, 1'i64, stateCount)
  bitAdd(bitConst, leftIdx, -prefixWeight[leftIdx - 1], stateCount)
  if rightIdx < stateCount:
    bitAdd(bitSlope, rightIdx + 1, -1'i64, stateCount)
    bitAdd(bitConst, rightIdx + 1, prefixWeight[rightIdx], stateCount)

proc rangeWeightedSum(leftIdx, rightIdx: int): int64 {.inline.} =
  let sumRight = prefixWeight[rightIdx] * bitSum(bitSlope, rightIdx) + bitSum(bitConst, rightIdx)
  let sumLeft = prefixWeight[leftIdx - 1] * bitSum(bitSlope, leftIdx - 1) + bitSum(bitConst, leftIdx - 1)
  result = sumRight - sumLeft

proc addPath(leafNode: int) {.inline.} =
  var curNode = leafNode
  while curNode > 0:
    let headNode = int(chainHead[curNode])
    let rightIdx = int(tin[curNode])
    if headNode == 0:
      if rightIdx >= 2:
        rangeAddOne(2, rightIdx)
    else:
      rangeAddOne(int(tin[headNode]), rightIdx)
    curNode = int(stLink[headNode])

proc queryPath(startNode: int): int64 {.inline.} =
  var total: int64 = 0
  var curNode = startNode
  while curNode > 0:
    let headNode = int(chainHead[curNode])
    let rightIdx = int(tin[curNode])
    if headNode == 0:
      if rightIdx >= 2:
        total += rangeWeightedSum(2, rightIdx)
    else:
      total += rangeWeightedSum(int(tin[headNode]), rightIdx)
    curNode = int(stLink[headNode])
  result = total

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  var textLen = 0
  if not readNextInt(inputData, scanPos, textLen):
    return
  var textStart = 0
  var textEnd = 0
  if not readNextDigitToken(inputData, scanPos, textStart, textEnd):
    return
  var textDigits = newSeq[uint8](textLen)
  for i in 0 ..< textLen:
    textDigits[i] = uint8(int(inputData[textStart + i]) - firstDigitValue)
  var queryCount = 0
  if not readNextInt(inputData, scanPos, queryCount):
    return

  buildSuffixAutomaton(textDigits, textLen)
  buildSuffixTreeAndHld(textDigits, textLen)

  var answers = newSeq[int64](queryCount)
  var bucketHead = newSeq[int32](textLen + 1)
  for pos in 0 .. textLen:
    bucketHead[pos] = -1
  var nextQuery = newSeq[int32](queryCount)
  var queryNode = newSeq[int32](queryCount)
  var queryPartialNode = newSeq[int32](queryCount)
  var queryPartialLen = newSeq[int32](queryCount)

  for queryIdx in 0 ..< queryCount:
    var patStart = 0
    var patEnd = 0
    if not readNextDigitToken(inputData, scanPos, patStart, patEnd):
      break
    let patLen = patEnd - patStart
    var curNode = 0
    var matched = 0
    var partialNode = 0
    var partialLen = 0
    var fullFound = false
    var firstOcc = textLen
    while matched < patLen:
      let firstDigit = int(inputData[patStart + matched]) - firstDigitValue
      let nextNode = int(stChild[curNode * alphabetSize + firstDigit])
      if nextNode == 0:
        break
      let sampleStart = int(minStart[nextNode])
      let edgeStart = int(stLen[curNode])
      let edgeEnd = int(stLen[nextNode])
      var edgePos = edgeStart
      while edgePos < edgeEnd and matched < patLen:
        if textDigits[sampleStart + edgePos] != uint8(int(inputData[patStart + matched]) - firstDigitValue):
          break
        inc edgePos
        inc matched
      if edgePos < edgeEnd:
        partialNode = nextNode
        partialLen = edgePos - edgeStart
        if matched == patLen:
          fullFound = true
          firstOcc = sampleStart
        break
      curNode = nextNode
      if matched == patLen:
        fullFound = true
        firstOcc = int(minStart[curNode])
    var limitPos = textLen
    if fullFound:
      answers[queryIdx] = int64(firstOcc + patLen)
      limitPos = firstOcc
    else:
      answers[queryIdx] = int64(textLen)
    if limitPos > 0 and (curNode > 0 or partialNode > 0):
      queryNode[queryIdx] = int32(curNode)
      queryPartialNode[queryIdx] = int32(partialNode)
      queryPartialLen[queryIdx] = int32(partialLen)
      nextQuery[queryIdx] = bucketHead[limitPos]
      bucketHead[limitPos] = int32(queryIdx)

  for pos in 0 ..< textLen:
    var qi = int(bucketHead[pos])
    while qi != -1:
      var extraCost = queryPath(int(queryNode[qi]))
      let pNode = int(queryPartialNode[qi])
      if pNode > 0:
        extraCost += int64(queryPartialLen[qi]) * bitSum(bitSlope, int(tin[pNode]))
      answers[qi] += extraCost
      qi = int(nextQuery[qi])
    addPath(int(leafOf[pos]))

  var tailQi = int(bucketHead[textLen])
  while tailQi != -1:
    var extraCost = queryPath(int(queryNode[tailQi]))
    let pNode = int(queryPartialNode[tailQi])
    if pNode > 0:
      extraCost += int64(queryPartialLen[tailQi]) * bitSum(bitSlope, int(tin[pNode]))
    answers[tailQi] += extraCost
    tailQi = int(nextQuery[tailQi])

  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for queryIdx in 0 ..< queryCount:
    outputBuffer.add $answers[queryIdx]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
