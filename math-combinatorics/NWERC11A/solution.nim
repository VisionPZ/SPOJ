{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  spaceCode = 32
  firstDigitCode = 48
  lastDigitCode = 57
  maxChooseLimit = 26
  maxPairSlots = 64

type
  Pair = object
    rowValue: int64
    chooseValue: int64

proc greatestCommonDivisor(firstValue, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue

proc compareBinomial(rowIndex: int64, chooseIndex: int, targetValue: int64): int =
  var currentValue: int64 = 1
  for step in 1 .. chooseIndex:
    let rawNumerator = rowIndex - int64(step) + 1
    let rawDenominator = int64(step)
    let commonFactor = greatestCommonDivisor(rawNumerator, rawDenominator)
    let reducedNumerator = rawNumerator div commonFactor
    let reducedDenominator = rawDenominator div commonFactor
    let reducedCurrent = currentValue div reducedDenominator
    if reducedCurrent > targetValue div reducedNumerator:
      return 1
    currentValue = reducedCurrent * reducedNumerator
  if currentValue < targetValue:
    return -1
  if currentValue == targetValue:
    return 0
  return 1

proc findRowForChoose(chooseIndex: int, targetValue: int64): int64 =
  var lowRow = int64(chooseIndex) * 2
  var highRow = lowRow
  while highRow < targetValue and compareBinomial(highRow, chooseIndex, targetValue) < 0:
    if highRow > targetValue div 2:
      highRow = targetValue
    else:
      highRow = highRow * 2
  while lowRow <= highRow:
    let midRow = lowRow + (highRow - lowRow) div 2
    let cmpResult = compareBinomial(midRow, chooseIndex, targetValue)
    if cmpResult == 0:
      return midRow
    elif cmpResult < 0:
      lowRow = midRow + 1
    else:
      highRow = midRow - 1
  return -1

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteCode = ord(inputData[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + int64(byteCode - firstDigitCode)
    inc scanPos
  return parsedValue

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solve() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add(' ')
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = ""
  var pairList: array[maxPairSlots, Pair]
  for caseIdx in 0 ..< caseCount:
    let targetValue = nextInt64(inputData, scanPos)
    var pairCount = 0
    pairList[pairCount] = Pair(rowValue: targetValue, chooseValue: 1)
    inc pairCount
    if targetValue > 2:
      pairList[pairCount] = Pair(rowValue: targetValue, chooseValue: targetValue - 1)
      inc pairCount
    for chooseIndex in 2 .. maxChooseLimit:
      if compareBinomial(int64(chooseIndex) * 2, chooseIndex, targetValue) > 0:
        break
      let foundRow = findRowForChoose(chooseIndex, targetValue)
      if foundRow != -1:
        pairList[pairCount] = Pair(rowValue: foundRow, chooseValue: int64(chooseIndex))
        inc pairCount
        let mirrorChoose = foundRow - int64(chooseIndex)
        if mirrorChoose != int64(chooseIndex):
          pairList[pairCount] = Pair(rowValue: foundRow, chooseValue: mirrorChoose)
          inc pairCount
    for outerIdx in 1 ..< pairCount:
      let currentPair = pairList[outerIdx]
      var insertIdx = outerIdx
      while insertIdx > 0 and (
          pairList[insertIdx - 1].rowValue > currentPair.rowValue or
          (pairList[insertIdx - 1].rowValue == currentPair.rowValue and
           pairList[insertIdx - 1].chooseValue > currentPair.chooseValue)):
        pairList[insertIdx] = pairList[insertIdx - 1]
        dec insertIdx
      pairList[insertIdx] = currentPair
    outputBuffer.add($pairCount)
    outputBuffer.add('\n')
    for idx in 0 ..< pairCount:
      if idx > 0:
        outputBuffer.add(' ')
      outputBuffer.add('(')
      outputBuffer.add($pairList[idx].rowValue)
      outputBuffer.add(',')
      outputBuffer.add($pairList[idx].chooseValue)
      outputBuffer.add(')')
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushBuffer(outputBuffer)
  flushBuffer(outputBuffer)

solve()
