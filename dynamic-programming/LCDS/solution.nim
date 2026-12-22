{.push checks: off.}
{.passC: "-O3".}

const
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  diffOffset = 2_000_000_000'i64
  bucketBits = 11
  bucketSize = 1 shl bucketBits
  bucketMask = uint64(bucketSize - 1)
  topBucketSize = 1 shl (32 - 2 * bucketBits)
  colBits = 16
  colMask = 0xFFFF'u64

proc nextInt(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  var isNegative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < inputData.len and inputData[scanPos] == '+':
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < inputData.len:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitValue)
    inc scanPos
  if isNegative: -parsedValue else: parsedValue

proc solve(firstSeq, secondSeq: seq[int64]): int =
  let firstLength = firstSeq.len
  let secondLength = secondSeq.len
  let maxPossible = if firstLength < secondLength: firstLength else: secondLength
  if maxPossible <= 1:
    return maxPossible
  let totalPairs = firstLength * secondLength
  var pairsMain = newSeq[uint64](totalPairs)
  var pairsTemp = newSeq[uint64](totalPairs)
  var countsLow: array[bucketSize, int]
  var countsMid: array[bucketSize, int]
  var countsHigh: array[topBucketSize, int]
  var writeIdx = 0
  for firstIdx in 0 ..< firstLength:
    let firstValue = firstSeq[firstIdx]
    var secondIdx = secondLength - 1
    while secondIdx >= 0:
      let shiftedDiff = uint64(firstValue - secondSeq[secondIdx] + diffOffset)
      pairsMain[writeIdx] = (shiftedDiff shl colBits) or uint64(secondIdx)
      inc countsLow[int(shiftedDiff and bucketMask)]
      inc countsMid[int((shiftedDiff shr bucketBits) and bucketMask)]
      inc countsHigh[int(shiftedDiff shr (2 * bucketBits))]
      inc writeIdx
      dec secondIdx
  var runningOffset = 0
  for bucketIdx in 0 ..< bucketSize:
    let bucketCount = countsLow[bucketIdx]
    countsLow[bucketIdx] = runningOffset
    runningOffset += bucketCount
  for pairIdx in 0 ..< totalPairs:
    let packedPair = pairsMain[pairIdx]
    let bucketKey = int((packedPair shr colBits) and bucketMask)
    pairsTemp[countsLow[bucketKey]] = packedPair
    inc countsLow[bucketKey]
  runningOffset = 0
  for bucketIdx in 0 ..< bucketSize:
    let bucketCount = countsMid[bucketIdx]
    countsMid[bucketIdx] = runningOffset
    runningOffset += bucketCount
  for pairIdx in 0 ..< totalPairs:
    let packedPair = pairsTemp[pairIdx]
    let bucketKey = int((packedPair shr (colBits + bucketBits)) and bucketMask)
    pairsMain[countsMid[bucketKey]] = packedPair
    inc countsMid[bucketKey]
  runningOffset = 0
  for bucketIdx in 0 ..< topBucketSize:
    let bucketCount = countsHigh[bucketIdx]
    countsHigh[bucketIdx] = runningOffset
    runningOffset += bucketCount
  for pairIdx in 0 ..< totalPairs:
    let packedPair = pairsMain[pairIdx]
    let bucketKey = int(packedPair shr (colBits + 2 * bucketBits))
    pairsTemp[countsHigh[bucketKey]] = packedPair
    inc countsHigh[bucketKey]
  var bestLength = 1
  var tails = newSeq[uint16](maxPossible)
  var groupStart = 0
  while groupStart < totalPairs:
    let currentDiff = pairsTemp[groupStart] shr colBits
    var groupEnd = groupStart + 1
    while groupEnd < totalPairs and (pairsTemp[groupEnd] shr colBits) == currentDiff:
      inc groupEnd
    if groupEnd - groupStart > bestLength:
      var tailLength = 0
      for pairIdx in groupStart ..< groupEnd:
        let colValue = uint16(pairsTemp[pairIdx] and colMask)
        if tailLength == 0 or colValue > tails[tailLength - 1]:
          tails[tailLength] = colValue
          inc tailLength
        else:
          var lowIdx = 0
          var highIdx = tailLength - 1
          while lowIdx < highIdx:
            let midIdx = (lowIdx + highIdx) shr 1
            if tails[midIdx] < colValue:
              lowIdx = midIdx + 1
            else:
              highIdx = midIdx
          tails[lowIdx] = colValue
      if tailLength > bestLength:
        bestLength = tailLength
        if bestLength == maxPossible:
          return bestLength
    groupStart = groupEnd
  bestLength

proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  let firstLength = int(nextInt(inputData, scanPos))
  let secondLength = int(nextInt(inputData, scanPos))
  var firstSeq = newSeq[int64](firstLength)
  for firstIdx in 0 ..< firstLength:
    firstSeq[firstIdx] = nextInt(inputData, scanPos)
  var secondSeq = newSeq[int64](secondLength)
  for secondIdx in 0 ..< secondLength:
    secondSeq[secondIdx] = nextInt(inputData, scanPos)
  let answer = solve(firstSeq, secondSeq)
  var outputBuffer = ""
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
