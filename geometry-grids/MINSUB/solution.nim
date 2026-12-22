{.push checks: off.}
{.passC: "-O3".}

const
  maxSide = 1000
  maxCells = maxSide * maxSide
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  radixBits = 10
  radixBuckets = 1 shl radixBits
  radixMask = uint32(radixBuckets - 1)
  highPassThreshold = int32(1 shl (2 * radixBits))

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  gridValues: array[maxCells, int32]
  sortedValues: array[maxCells, int32]
  scratchValues: array[maxCells, int32]
  colHeights: array[maxSide + 1, int32]
  stackCol: array[maxSide + 2, int32]
  stackHeight: array[maxSide + 2, int32]
  bucketLow: array[radixBuckets, int32]
  bucketMid: array[radixBuckets, int32]
  bucketHigh: array[radixBuckets, int32]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    if inputBuf[inputPos] > ' ':
      break
    inc inputPos
  var value = 0
  while true:
    let ch = inputBuf[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (ord(ch) - firstDigitCode)
    inc inputPos
    if inputPos >= inputLen:
      if not refillInput():
        break
  parsed = value
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeAnswer(minVal: int32, bestArea: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  writeInt(int(minVal))
  outputBuf[outputPos] = ' '
  inc outputPos
  writeInt(bestArea)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc sortValues(cellCount: int, maxVal: int32) =
  if maxVal < int32(radixBuckets):
    for bucketIdx in 0 ..< radixBuckets:
      bucketLow[bucketIdx] = 0'i32
    for cellIdx in 0 ..< cellCount:
      inc bucketLow[int(gridValues[cellIdx])]
    var writeIdx = 0
    for val in 0 .. int(maxVal):
      let freq = int(bucketLow[val])
      for rep in 0 ..< freq:
        sortedValues[writeIdx] = int32(val)
        inc writeIdx
    return
  for bucketIdx in 0 ..< radixBuckets:
    bucketLow[bucketIdx] = 0'i32
    bucketMid[bucketIdx] = 0'i32
    bucketHigh[bucketIdx] = 0'i32
  let needHigh = maxVal >= highPassThreshold
  for cellIdx in 0 ..< cellCount:
    let bits = uint32(gridValues[cellIdx])
    inc bucketLow[int(bits and radixMask)]
    inc bucketMid[int((bits shr radixBits) and radixMask)]
    if needHigh:
      inc bucketHigh[int(bits shr (2 * radixBits))]
  var offsetLow = 0'i32
  var offsetMid = 0'i32
  var offsetHigh = 0'i32
  for bucketIdx in 0 ..< radixBuckets:
    let countLow = bucketLow[bucketIdx]
    bucketLow[bucketIdx] = offsetLow
    offsetLow = offsetLow + countLow
    let countMid = bucketMid[bucketIdx]
    bucketMid[bucketIdx] = offsetMid
    offsetMid = offsetMid + countMid
    if needHigh:
      let countHigh = bucketHigh[bucketIdx]
      bucketHigh[bucketIdx] = offsetHigh
      offsetHigh = offsetHigh + countHigh
  for cellIdx in 0 ..< cellCount:
    let val = gridValues[cellIdx]
    let bucketIdx = int(uint32(val) and radixMask)
    scratchValues[int(bucketLow[bucketIdx])] = val
    inc bucketLow[bucketIdx]
  for cellIdx in 0 ..< cellCount:
    let val = scratchValues[cellIdx]
    let bucketIdx = int((uint32(val) shr radixBits) and radixMask)
    sortedValues[int(bucketMid[bucketIdx])] = val
    inc bucketMid[bucketIdx]
  if needHigh:
    for cellIdx in 0 ..< cellCount:
      let val = sortedValues[cellIdx]
      let bucketIdx = int(uint32(val) shr (2 * radixBits))
      scratchValues[int(bucketHigh[bucketIdx])] = val
      inc bucketHigh[bucketIdx]
    for cellIdx in 0 ..< cellCount:
      sortedValues[cellIdx] = scratchValues[cellIdx]

proc largestRectArea(rows, cols, needArea: int, threshold: int32, earlyStop: bool): int =
  for colIdx in 0 .. cols:
    colHeights[colIdx] = 0'i32
  let minHeight = (needArea + cols - 1) div cols
  var bestArea = 0
  for rowIdx in 0 ..< rows:
    let rowBase = rowIdx * cols
    var heightSum = 0
    for colIdx in 0 ..< cols:
      let okFlag = int32(ord(gridValues[rowBase + colIdx] >= threshold))
      let nextHeight = (colHeights[colIdx] + 1'i32) and (-okFlag)
      colHeights[colIdx] = nextHeight
      heightSum = heightSum + int(nextHeight)
    if earlyStop and (rowIdx + 1 < minHeight or heightSum < needArea):
      continue
    if not earlyStop and heightSum <= bestArea:
      continue
    var topIdx = 0
    stackHeight[0] = 0'i32
    stackCol[0] = -1'i32
    for colIdx in 0 .. cols:
      let curHeight = colHeights[colIdx]
      var startCol = int32(colIdx)
      while stackHeight[topIdx] > curHeight:
        let rectHeight = int(stackHeight[topIdx])
        startCol = stackCol[topIdx]
        dec topIdx
        let area = rectHeight * (colIdx - int(startCol))
        if area > bestArea:
          bestArea = area
          if earlyStop and bestArea >= needArea:
            return bestArea
      if stackHeight[topIdx] < curHeight:
        inc topIdx
        stackHeight[topIdx] = curHeight
        stackCol[topIdx] = startCol
  return bestArea

proc solveCase(rows, cols, needArea: int, minVal, maxVal: int32) =
  let totalCells = rows * cols
  if minVal == maxVal or needArea == totalCells:
    writeAnswer(minVal, totalCells)
    return
  if needArea == 1:
    writeAnswer(maxVal, largestRectArea(rows, cols, 1, maxVal, false))
    return
  sortValues(totalCells, maxVal)
  let upperIdx = totalCells - needArea
  var uniqueCount = 0
  var prevVal = -1'i32
  for cellIdx in 0 .. upperIdx:
    let val = sortedValues[cellIdx]
    if val != prevVal:
      sortedValues[uniqueCount] = val
      inc uniqueCount
      prevVal = val
  var leftIdx = 0
  var rightIdx = uniqueCount - 1
  var bestIdx = 0
  while leftIdx <= rightIdx:
    let midIdx = (leftIdx + rightIdx) shr 1
    if largestRectArea(rows, cols, needArea, sortedValues[midIdx], true) >= needArea:
      bestIdx = midIdx
      leftIdx = midIdx + 1
    else:
      rightIdx = midIdx - 1
  let bestMin = sortedValues[bestIdx]
  let bestArea = largestRectArea(rows, cols, needArea, bestMin, false)
  writeAnswer(bestMin, bestArea)

proc main() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIdx in 0 ..< caseCount:
    var rawRows = 0
    var rawCols = 0
    var needArea = 0
    discard readNextInt(rawRows)
    discard readNextInt(rawCols)
    discard readNextInt(needArea)
    let transposed = rawRows < rawCols
    let rows = if transposed: rawCols else: rawRows
    let cols = if transposed: rawRows else: rawCols
    var minVal = high(int32)
    var maxVal = 0'i32
    if not transposed:
      let totalCells = rows * cols
      for cellIdx in 0 ..< totalCells:
        var cellVal = 0
        discard readNextInt(cellVal)
        let entry = int32(cellVal)
        gridValues[cellIdx] = entry
        if entry < minVal:
          minVal = entry
        if entry > maxVal:
          maxVal = entry
    else:
      for rawRow in 0 ..< rawRows:
        for rawCol in 0 ..< rawCols:
          var cellVal = 0
          discard readNextInt(cellVal)
          let entry = int32(cellVal)
          gridValues[rawCol * cols + rawRow] = entry
          if entry < minVal:
            minVal = entry
          if entry > maxVal:
            maxVal = entry
    solveCase(rows, cols, needArea, minVal, maxVal)
  flushOutput()

main()
