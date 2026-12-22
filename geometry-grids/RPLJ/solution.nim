{.push checks: off.}
{.passC: "-O3".}

const
  maxGridSide = 1000
  gridStrideMax = maxGridSide + 2
  infDist = int16(4000)
  freeCell = uint8(0)
  mapACell = uint8(1)
  mapBCell = uint8(2)
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  initialInputBytes = 1 shl 20
  firstDigitValue = 48

var
  gridCells: array[gridStrideMax * gridStrideMax, uint8]
  chebDist: array[gridStrideMax * gridStrideMax, int16]
  bfsQueue: array[maxGridSide * maxGridSide, int32]
  colLastA: array[gridStrideMax, int32]
  colLastB: array[gridStrideMax, int32]

proc readAllInput(): string =
  result = newString(initialInputBytes)
  var totalBytes = 0
  while true:
    let bytesRead = readBuffer(stdin, addr result[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
    if totalBytes + readChunkBytes > result.len:
      result.setLen(result.len * 2)
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc findMinAligned(gridSide: int): int16 =
  let stride = gridSide + 2
  var bestAligned = infDist
  for col in 1..gridSide:
    colLastA[col] = -1
    colLastB[col] = -1
  for row in 1..gridSide:
    let rowBase = row * stride
    let rowIdx = int32(row)
    var lastA = -1
    var lastB = -1
    for col in 1..gridSide:
      let cellMark = gridCells[rowBase + col]
      if cellMark == mapACell:
        if lastB > 0:
          let dist = int16(col - lastB)
          if dist < bestAligned:
            bestAligned = dist
        let prevRowB = int(colLastB[col])
        if prevRowB > 0:
          let dist = int16(row - prevRowB)
          if dist < bestAligned:
            bestAligned = dist
        lastA = col
        colLastA[col] = rowIdx
      elif cellMark == mapBCell:
        if lastA > 0:
          let dist = int16(col - lastA)
          if dist < bestAligned:
            bestAligned = dist
        let prevRowA = int(colLastA[col])
        if prevRowA > 0:
          let dist = int16(row - prevRowA)
          if dist < bestAligned:
            bestAligned = dist
        lastB = col
        colLastB[col] = rowIdx
  return bestAligned

proc globalMinChebAtLeast(gridSide: int, limitDist: int16): bool =
  let stride = gridSide + 2
  let bottomRow = gridSide + 1
  for col in 0..bottomRow:
    chebDist[col] = infDist
    chebDist[bottomRow * stride + col] = infDist
  for row in 1..gridSide:
    let rowBase = row * stride
    let prevRowBase = rowBase - stride
    chebDist[rowBase] = infDist
    chebDist[rowBase + bottomRow] = infDist
    var prevDist = infDist
    for col in 1..gridSide:
      let cellIdx = rowBase + col
      let cellMark = gridCells[cellIdx]
      if cellMark == mapACell:
        chebDist[cellIdx] = 0
        prevDist = 0
      else:
        let upperIdx = prevRowBase + col
        var bestDist = chebDist[upperIdx]
        let upperLeft = chebDist[upperIdx - 1]
        let upperRight = chebDist[upperIdx + 1]
        if upperLeft < bestDist:
          bestDist = upperLeft
        if upperRight < bestDist:
          bestDist = upperRight
        if prevDist < bestDist:
          bestDist = prevDist
        inc bestDist
        if bestDist > infDist:
          bestDist = infDist
        chebDist[cellIdx] = bestDist
        prevDist = bestDist
        if cellMark == mapBCell and bestDist < limitDist:
          return false
    prevDist = infDist
    for col in countdown(gridSide, 1):
      let cellIdx = rowBase + col
      let currentDist = chebDist[cellIdx]
      if currentDist == 0:
        prevDist = 0
      else:
        let rightCandidate = prevDist + 1
        var updatedDist = currentDist
        if rightCandidate < updatedDist:
          updatedDist = rightCandidate
          chebDist[cellIdx] = updatedDist
        prevDist = updatedDist
        if gridCells[cellIdx] == mapBCell and updatedDist < limitDist:
          return false
  for row in countdown(gridSide, 1):
    let rowBase = row * stride
    let nextRowBase = rowBase + stride
    for col in 1..gridSide:
      let cellIdx = rowBase + col
      let cellMark = gridCells[cellIdx]
      if cellMark != mapACell:
        let lowerIdx = nextRowBase + col
        var bestDist = chebDist[cellIdx]
        var lowerDist = chebDist[lowerIdx]
        let lowerLeft = chebDist[lowerIdx - 1]
        let lowerRight = chebDist[lowerIdx + 1]
        if lowerLeft < lowerDist:
          lowerDist = lowerLeft
        if lowerRight < lowerDist:
          lowerDist = lowerRight
        inc lowerDist
        if lowerDist < bestDist:
          bestDist = lowerDist
          chebDist[cellIdx] = bestDist
        if cellMark == mapBCell and bestDist < limitDist:
          return false
  return true

proc solveCase(inputData: string, scanPos: var int): int =
  let gridSide = nextInt(inputData, scanPos)
  let stride = gridSide + 2
  let inputLen = inputData.len
  for col in 0..gridSide + 1:
    gridCells[col] = freeCell
    gridCells[(gridSide + 1) * stride + col] = freeCell
  var firstStarIdx = -1
  for row in 1..gridSide:
    let rowBase = row * stride
    gridCells[rowBase] = freeCell
    gridCells[rowBase + gridSide + 1] = freeCell
    for col in 1..gridSide:
      while scanPos < inputLen and inputData[scanPos] != '-' and inputData[scanPos] != '*':
        inc scanPos
      let cellIdx = rowBase + col
      if inputData[scanPos] == '*':
        gridCells[cellIdx] = mapBCell
        if firstStarIdx < 0:
          firstStarIdx = cellIdx
      else:
        gridCells[cellIdx] = freeCell
      inc scanPos
  if firstStarIdx < 0:
    return 0
  var queueHead = 0
  var queueTail = 0
  gridCells[firstStarIdx] = mapACell
  bfsQueue[queueTail] = int32(firstStarIdx)
  inc queueTail
  while queueHead < queueTail:
    let currentIdx = int(bfsQueue[queueHead])
    inc queueHead
    let northIdx = currentIdx - stride
    if gridCells[northIdx] == mapBCell:
      gridCells[northIdx] = mapACell
      bfsQueue[queueTail] = int32(northIdx)
      inc queueTail
    let southIdx = currentIdx + stride
    if gridCells[southIdx] == mapBCell:
      gridCells[southIdx] = mapACell
      bfsQueue[queueTail] = int32(southIdx)
      inc queueTail
    let westIdx = currentIdx - 1
    if gridCells[westIdx] == mapBCell:
      gridCells[westIdx] = mapACell
      bfsQueue[queueTail] = int32(westIdx)
      inc queueTail
    let eastIdx = currentIdx + 1
    if gridCells[eastIdx] == mapBCell:
      gridCells[eastIdx] = mapACell
      bfsQueue[queueTail] = int32(eastIdx)
      inc queueTail
  let minAligned = findMinAligned(gridSide)
  if minAligned >= infDist:
    return 0
  if globalMinChebAtLeast(gridSide, minAligned):
    return 1
  return 0

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 1..testCount:
    let answer = solveCase(inputData, scanPos)
    outputBuffer.add "Scenario #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    if answer == 1:
      outputBuffer.add "1\n"
    else:
      outputBuffer.add "0\n"
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)

main()
