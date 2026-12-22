{.push checks: off.}
{.passC: "-O3".}

const
  digitZeroCode = 48
  initialCapacity = 16

var
  lineBuffer = ""
  tokenList: seq[string] = @[]
  tokenPos = 0
  outputBuffer = newStringOfCap(1 shl 18)
  zeroList = newSeq[int](initialCapacity)
  oneList = newSeq[int](initialCapacity)
  nextZeroList = newSeq[int](initialCapacity)
  nextOneList = newSeq[int](initialCapacity)

proc ensureCapacity(size: int) =
  if zeroList.len < size:
    zeroList.setLen(size)
    oneList.setLen(size)
    nextZeroList.setLen(size)
    nextOneList.setLen(size)

proc nextToken(): string =
  while tokenPos >= tokenList.len:
    if not readLine(stdin, lineBuffer):
      return ""
    tokenList.setLen(0)
    tokenPos = 0
    var pos = 0
    let limit = lineBuffer.len
    while pos < limit:
      while pos < limit and lineBuffer[pos] <= ' ':
        inc pos
      if pos >= limit:
        break
      let startPos = pos
      while pos < limit and lineBuffer[pos] > ' ':
        inc pos
      tokenList.add lineBuffer[startPos ..< pos]
  result = tokenList[tokenPos]
  inc tokenPos

proc parseNonNegInt(text: string): int =
  result = 0
  for ch in text:
    if ch >= '0' and ch <= '9':
      result = result * 10 + (int(ch) - digitZeroCode)

proc appendMergedRange(leftItems: var seq[int], leftStart, leftEnd: int,
                       rightItems: var seq[int], rightStart, rightEnd: int,
                       dest: var seq[int]): int =
  var leftIdx = leftStart
  var rightIdx = rightStart
  var outIdx = 0
  while leftIdx < leftEnd and rightIdx < rightEnd:
    let leftVal = leftItems[leftIdx]
    let rightVal = rightItems[rightIdx]
    if leftVal < rightVal:
      dest[outIdx] = leftVal
      inc leftIdx
    else:
      dest[outIdx] = rightVal
      inc rightIdx
    inc outIdx
  while leftIdx < leftEnd:
    dest[outIdx] = leftItems[leftIdx]
    inc leftIdx
    inc outIdx
  while rightIdx < rightEnd:
    dest[outIdx] = rightItems[rightIdx]
    inc rightIdx
    inc outIdx
  result = outIdx

proc writeMergedQuery(leftItems: var seq[int], leftStart, leftEnd: int,
                      rightItems: var seq[int], rightStart, rightEnd: int) =
  let queryCount = (leftEnd - leftStart) + (rightEnd - rightStart)
  outputBuffer.setLen(0)
  outputBuffer.add "QUERY "
  outputBuffer.add $queryCount
  var leftIdx = leftStart
  var rightIdx = rightStart
  while leftIdx < leftEnd and rightIdx < rightEnd:
    let leftVal = leftItems[leftIdx]
    let rightVal = rightItems[rightIdx]
    outputBuffer.add ' '
    if leftVal < rightVal:
      outputBuffer.add $leftVal
      inc leftIdx
    else:
      outputBuffer.add $rightVal
      inc rightIdx
  while leftIdx < leftEnd:
    outputBuffer.add ' '
    outputBuffer.add $leftItems[leftIdx]
    inc leftIdx
  while rightIdx < rightEnd:
    outputBuffer.add ' '
    outputBuffer.add $rightItems[rightIdx]
    inc rightIdx
  outputBuffer.add '\n'
  stdout.write outputBuffer
  flushFile(stdout)

proc canSolve(budget, zeroCount, oneCount: int64): bool =
  if zeroCount + oneCount <= 1:
    return true
  if budget <= 0:
    return false
  let capacity = 1'i64 shl int(budget)
  if zeroCount == 0:
    return oneCount <= capacity
  if zeroCount * (budget + 1) + oneCount > capacity:
    return false
  if (zeroCount and 1) == 1:
    let halfZero = zeroCount shr 1
    if (halfZero + 1) * budget + halfZero > (capacity shr 1):
      return false
  return true

proc minQueries(zeroCount, oneCount: int64): int64 =
  var budget = 0'i64
  while not canSolve(budget, zeroCount, oneCount):
    inc budget
  result = budget

proc chooseSplit(budget, zeroCount, oneCount: int64,
                 takeZero, takeOne: var int64) =
  if zeroCount == 0:
    takeZero = 0
    takeOne = oneCount shr 1
    return
  let totalActive = zeroCount + oneCount
  let nextBudget = budget - 1
  let halfZero = zeroCount shr 1
  var found = false
  var bestDiff = high(int64)
  var bestZero = halfZero
  var bestOne = 0'i64
  for candidateZero in halfZero .. (zeroCount - halfZero):
    let targetTwo = (zeroCount - 2 * candidateZero) * nextBudget + oneCount
    var centerOne = targetTwo div 2
    if centerOne < 0:
      centerOne = 0
    if centerOne > oneCount:
      centerOne = oneCount
    var lowOne = centerOne - 2
    if lowOne < 0:
      lowOne = 0
    var highOne = centerOne + 2
    if highOne > oneCount:
      highOne = oneCount
    for candidateOne in lowOne .. highOne:
      let querySize = candidateZero + candidateOne
      if querySize <= 0 or querySize >= totalActive:
        continue
      let yesZero = candidateZero
      let yesOne = zeroCount - candidateZero + candidateOne
      let noZero = zeroCount - candidateZero
      let noOne = candidateZero + oneCount - candidateOne
      if canSolve(nextBudget, yesZero, yesOne) and canSolve(nextBudget, noZero, noOne):
        let yesVol = yesZero * budget + yesOne
        let noVol = noZero * budget + noOne
        var diff = yesVol - noVol
        if diff < 0:
          diff = -diff
        if not found or diff < bestDiff:
          found = true
          bestDiff = diff
          bestZero = candidateZero
          bestOne = candidateOne
  if found:
    takeZero = bestZero
    takeOne = bestOne
    return
  takeZero = halfZero
  let capacityHalf = 1'i64 shl int(nextBudget)
  let yesLimit = capacityHalf - halfZero * budget - (zeroCount - halfZero)
  let noNeed = oneCount - (capacityHalf - (zeroCount - halfZero) * budget - halfZero)
  var pickedOne = if noNeed > 0: noNeed else: 0'i64
  if pickedOne > oneCount:
    pickedOne = oneCount
  if yesLimit >= 0 and pickedOne > yesLimit:
    pickedOne = yesLimit
  if takeZero + pickedOne <= 0:
    pickedOne = 1
  if takeZero + pickedOne >= totalActive:
    pickedOne = totalActive - 1 - takeZero
  takeOne = pickedOne

proc playGame() =
  stdout.write "START_GAME\n"
  flushFile(stdout)
  let nToken = nextToken()
  let maxToken = nextToken()
  if nToken.len == 0 or maxToken.len == 0:
    return
  let rangeSize = parseNonNegInt(nToken)
  ensureCapacity(rangeSize)
  var zeroCount = rangeSize
  var oneCount = 0
  for i in 0 ..< rangeSize:
    zeroList[i] = i + 1
  var budget = minQueries(zeroCount.int64, 0)
  while zeroCount + oneCount > 1:
    var takeZero = 0'i64
    var takeOne = 0'i64
    chooseSplit(budget, zeroCount.int64, oneCount.int64, takeZero, takeOne)
    let splitZero = int(takeZero)
    let splitOne = int(takeOne)
    let totalActive = zeroCount + oneCount
    let queryCount = splitZero + splitOne
    let flipped = queryCount * 2 > totalActive
    if flipped:
      writeMergedQuery(zeroList, splitZero, zeroCount, oneList, splitOne, oneCount)
    else:
      writeMergedQuery(zeroList, 0, splitZero, oneList, 0, splitOne)
    let replyToken = nextToken()
    if replyToken.len == 0:
      return
    var isYes = (replyToken[0] == 'Y' or replyToken[0] == 'y')
    if flipped:
      isYes = not isYes
    var newZeroCount = 0
    var newOneCount = 0
    if isYes:
      for i in 0 ..< splitZero:
        nextZeroList[i] = zeroList[i]
      newZeroCount = splitZero
      newOneCount = appendMergedRange(zeroList, splitZero, zeroCount, oneList, 0, splitOne, nextOneList)
    else:
      let keepZero = zeroCount - splitZero
      for i in 0 ..< keepZero:
        nextZeroList[i] = zeroList[splitZero + i]
      newZeroCount = keepZero
      newOneCount = appendMergedRange(zeroList, 0, splitZero, oneList, splitOne, oneCount, nextOneList)
    swap(zeroList, nextZeroList)
    swap(oneList, nextOneList)
    zeroCount = newZeroCount
    oneCount = newOneCount
    budget = minQueries(zeroCount.int64, oneCount.int64)
  let answer = if zeroCount == 1: zeroList[0] elif oneCount == 1: oneList[0] else: 1
  outputBuffer.setLen(0)
  outputBuffer.add "ANSWER "
  outputBuffer.add $answer
  outputBuffer.add '\n'
  stdout.write outputBuffer
  flushFile(stdout)

let gameCountToken = nextToken()
if gameCountToken.len > 0:
  let gameCount = parseNonNegInt(gameCountToken)
  for i in 0 ..< gameCount:
    playGame()
