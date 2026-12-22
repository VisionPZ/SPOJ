{.push checks: off.}
{.passC: "-O3".}

const maxCombinedItems = 17
const maxSubsetSums = (1 shl maxCombinedItems) + 4
const sentinelSum = high(int64) div 4
const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const lastDigitCode = 57
const minusChar = '-'
const spaceChar = ' '
const newlineChar = '\n'

var firstBuffer: array[maxSubsetSums, int64]
var secondBuffer: array[maxSubsetSums, int64]
var itemValues: array[maxCombinedItems, int64]
var outputBuffer = newStringOfCap(flushBlockBytes + 128)

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= spaceChar:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if inputData[scanPos] == minusChar:
    isNegative = true
    inc scanPos
  var accumulator: int64 = 0
  while scanPos < totalLen:
    let charCode = int(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    accumulator = accumulator * 10 + int64(charCode - firstDigitCode)
    inc scanPos
  parsedValue = if isNegative: -accumulator else: accumulator
  return true

proc sortItemsAscending(itemCount: int) =
  for outerIdx in 1 ..< itemCount:
    let currentValue = itemValues[outerIdx]
    var shiftIdx = outerIdx - 1
    while shiftIdx >= 0 and itemValues[shiftIdx] > currentValue:
      itemValues[shiftIdx + 1] = itemValues[shiftIdx]
      dec shiftIdx
    itemValues[shiftIdx + 1] = currentValue

proc flushOutput(forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen 0

proc solveCase(itemCount: int, zeroCount: int, minusTotal: int64, spanLength: int64) =
  sortItemsAscending(itemCount)
  var sourcePtr = addr firstBuffer
  var targetPtr = addr secondBuffer
  sourcePtr[0] = 0
  var currentLen = 1
  for itemIdx in 0 ..< itemCount:
    let addValue = itemValues[itemIdx]
    if sourcePtr[currentLen - 1] <= addValue:
      for copyIdx in 0 ..< currentLen:
        let baseValue = sourcePtr[copyIdx]
        targetPtr[copyIdx] = baseValue
        targetPtr[copyIdx + currentLen] = baseValue + addValue
    else:
      var leftIdx = 0
      var rightIdx = 0
      var writeIdx = 0
      while leftIdx < currentLen and rightIdx < currentLen:
        let leftValue = sourcePtr[leftIdx]
        let rightValue = sourcePtr[rightIdx] + addValue
        let takeLeft = leftValue <= rightValue
        targetPtr[writeIdx] = if takeLeft: leftValue else: rightValue
        inc leftIdx, ord(takeLeft)
        inc rightIdx, ord(not takeLeft)
        inc writeIdx
      while leftIdx < currentLen:
        targetPtr[writeIdx] = sourcePtr[leftIdx]
        inc leftIdx
        inc writeIdx
      while rightIdx < currentLen:
        targetPtr[writeIdx] = sourcePtr[rightIdx] + addValue
        inc rightIdx
        inc writeIdx
    currentLen = currentLen shl 1
    let tempPtr = sourcePtr
    sourcePtr = targetPtr
    targetPtr = tempPtr
  sourcePtr[currentLen] = sentinelSum
  let maxDiff = spanLength - 1
  var windowRight = 0
  var bestCount = 0
  var bestRawStart: int64 = 0
  for windowLeft in 0 ..< currentLen:
    let windowLimit = sourcePtr[windowLeft] + maxDiff
    while sourcePtr[windowRight] <= windowLimit:
      inc windowRight
    let waysInWindow = windowRight - windowLeft
    if waysInWindow > bestCount:
      bestCount = waysInWindow
      bestRawStart = sourcePtr[windowLeft]
    if windowRight == currentLen:
      break
  let startValue = bestRawStart - minusTotal
  let endValue = startValue + maxDiff
  let totalWays = int64(bestCount) shl zeroCount
  outputBuffer.add $startValue
  outputBuffer.add spaceChar
  outputBuffer.add $endValue
  outputBuffer.add spaceChar
  outputBuffer.add $totalWays
  outputBuffer.add newlineChar
  flushOutput(false)

proc runSolver() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add newlineChar
  var scanPos = 0
  var borrowCountVal: int64 = 0
  var lendCountVal: int64 = 0
  while readNextInt(inputData, scanPos, borrowCountVal):
    if not readNextInt(inputData, scanPos, lendCountVal):
      break
    let borrowCount = int(borrowCountVal)
    let lendCount = int(lendCountVal)
    var itemCount = 0
    var zeroCount = 0
    var minusTotal: int64 = 0
    var amount: int64 = 0
    for borrowIdx in 0 ..< borrowCount:
      discard readNextInt(inputData, scanPos, amount)
      if amount == 0:
        inc zeroCount
      else:
        itemValues[itemCount] = amount
        inc itemCount
    for lendIdx in 0 ..< lendCount:
      discard readNextInt(inputData, scanPos, amount)
      minusTotal += amount
      if amount == 0:
        inc zeroCount
      else:
        itemValues[itemCount] = amount
        inc itemCount
    var spanLength: int64 = 1
    discard readNextInt(inputData, scanPos, spanLength)
    solveCase(itemCount, zeroCount, minusTotal, spanLength)
  flushOutput(true)

runSolver()
