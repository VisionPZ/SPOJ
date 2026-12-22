{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const lastDigitValue = 57
const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const maxCols = 3005

var inputData = newString(readChunkBytes)
var totalBytes = 0
var outputBuffer = newStringOfCap(flushBlockBytes)

var rowBuf: array[3, array[maxCols, int32]]
var upRow: array[maxCols, int32]
var upCol: array[maxCols, int32]
var heightEnd: array[maxCols, int32]
var heightInner: array[maxCols, int32]
var stackCol: array[maxCols, int]

proc readAllInput() =
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)

proc nextInt(scanPos: var int): int32 =
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int32 = 0
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i32 + int32(byteVal - firstDigitValue)
    inc scanPos
  result = parsedValue

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendAnswer(value: int32) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc solveCase(scanPos: var int): int32 =
  let rowCount = int(nextInt(scanPos))
  let colCount = int(nextInt(scanPos))
  let cappedRows = if rowCount < 2: rowCount else: 2
  let cappedCols = if colCount < 2: colCount else: 2
  var bestArea = int32(cappedRows * cappedCols)
  var currSlot = 0
  var prev1Slot = 2
  var prev2Slot = 1
  for rowIndex in 0 ..< rowCount:
    for colIdx in 0 ..< colCount:
      rowBuf[currSlot][colIdx] = nextInt(scanPos)
    if colCount >= 3:
      var singleRun: int32 = 0
      var doubleRun: int32 = 0
      if rowIndex == 0:
        for colIdx in 1 .. colCount - 2:
          let leftVal = rowBuf[currSlot][colIdx - 1]
          let midVal = rowBuf[currSlot][colIdx]
          let rightVal = rowBuf[currSlot][colIdx + 1]
          if leftVal + rightVal == (midVal shl 1):
            upRow[colIdx] = 1'i32
            inc singleRun
            let areaOne = singleRun + 2'i32
            if areaOne > bestArea:
              bestArea = areaOne
          else:
            upRow[colIdx] = 0'i32
            singleRun = 0'i32
      else:
        for colIdx in 1 .. colCount - 2:
          let leftVal = rowBuf[currSlot][colIdx - 1]
          let midVal = rowBuf[currSlot][colIdx]
          let rightVal = rowBuf[currSlot][colIdx + 1]
          if leftVal + rightVal == (midVal shl 1):
            let streak = upRow[colIdx] + 1'i32
            upRow[colIdx] = streak
            inc singleRun
            let areaOne = singleRun + 2'i32
            if areaOne > bestArea:
              bestArea = areaOne
            if streak >= 2'i32:
              inc doubleRun
              let areaTwo = (doubleRun + 2'i32) shl 1
              if areaTwo > bestArea:
                bestArea = areaTwo
            else:
              doubleRun = 0'i32
          else:
            upRow[colIdx] = 0'i32
            singleRun = 0'i32
            doubleRun = 0'i32
    if rowIndex >= 2:
      if rowIndex == 2:
        for colIdx in 0 ..< colCount:
          let topVal = rowBuf[prev2Slot][colIdx]
          let midVal = rowBuf[prev1Slot][colIdx]
          let botVal = rowBuf[currSlot][colIdx]
          if topVal + botVal == (midVal shl 1):
            upCol[colIdx] = 1'i32
          else:
            upCol[colIdx] = 0'i32
      else:
        for colIdx in 0 ..< colCount:
          let topVal = rowBuf[prev2Slot][colIdx]
          let midVal = rowBuf[prev1Slot][colIdx]
          let botVal = rowBuf[currSlot][colIdx]
          if topVal + botVal == (midVal shl 1):
            upCol[colIdx] = upCol[colIdx] + 1'i32
          else:
            upCol[colIdx] = 0'i32
      for colIdx in 0 ..< colCount:
        let colStreak = upCol[colIdx]
        let endHeight = colStreak + 2'i32
        heightEnd[colIdx] = endHeight
        if colStreak > 0'i32 and endHeight > bestArea:
          bestArea = endHeight
        if colIdx > 0:
          let prevStreak = upCol[colIdx - 1]
          let pairStreak = if prevStreak < colStreak: prevStreak else: colStreak
          if pairStreak > 0'i32:
            let areaPair = (pairStreak + 2'i32) shl 1
            if areaPair > bestArea:
              bestArea = areaPair
      if colCount >= 3:
        for colIdx in 1 .. colCount - 2:
          let rowStreak = upRow[colIdx]
          let endHeight = heightEnd[colIdx]
          heightInner[colIdx] = if rowStreak < endHeight: rowStreak else: endHeight
        var stackLen = 0
        for colIdx in 1 .. colCount - 1:
          let curHeight = if colIdx < colCount - 1: heightInner[colIdx] else: 0'i32
          while stackLen > 0 and heightInner[stackCol[stackLen - 1]] >= curHeight:
            let poppedCol = stackCol[stackLen - 1]
            dec stackLen
            let barHeight = heightInner[poppedCol]
            if barHeight >= 3'i32:
              let leftIn = if stackLen > 0: stackCol[stackLen - 1] + 1 else: 1
              let rightIn = colIdx - 1
              let baseWidth = int32(rightIn - leftIn + 1)
              let leftEnd = heightEnd[leftIn - 1]
              let rightEnd = heightEnd[rightIn + 1]
              var width = baseWidth
              if leftEnd >= barHeight:
                inc width
              if rightEnd >= barHeight:
                inc width
              let areaBase = barHeight * width
              if areaBase > bestArea:
                bestArea = areaBase
              if leftEnd >= 3'i32 and leftEnd < barHeight:
                var leftWidth = baseWidth + 1'i32
                if rightEnd >= leftEnd:
                  inc leftWidth
                let areaLeft = leftEnd * leftWidth
                if areaLeft > bestArea:
                  bestArea = areaLeft
              if rightEnd >= 3'i32 and rightEnd < barHeight:
                var rightWidth = baseWidth + 1'i32
                if leftEnd >= rightEnd:
                  inc rightWidth
                let areaRight = rightEnd * rightWidth
                if areaRight > bestArea:
                  bestArea = areaRight
          if colIdx < colCount - 1:
            stackCol[stackLen] = colIdx
            inc stackLen
    prev2Slot = prev1Slot
    prev1Slot = currSlot
    inc currSlot
    if currSlot == 3:
      currSlot = 0
  result = bestArea

proc main() =
  readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt(scanPos))
  for caseIndex in 0 ..< caseCount:
    appendAnswer(solveCase(scanPos))
  flushOutput()

main()
