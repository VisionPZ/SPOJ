{.push checks: off.}
{.passC: "-O3".}

const maxGridSide = 1000
const maxCells = maxGridSide * maxGridSide
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const blockRight: uint8 = 1'u8
const blockDown: uint8 = 2'u8
const blockLeft: uint8 = 4'u8
const blockUp: uint8 = 8'u8

var edgeMask: seq[uint8]
var visitStamp: seq[int32]
var bfsQueue: seq[int32]
var rowDiff: seq[int32]
var colDiff: seq[int32]
var colActive: array[maxGridSide, int32]
var currentStamp: int32 = 0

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

proc readNextTokenChar(inputData: string, scanPos: var int, tokenChar: var char): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let currentChar = inputData[scanPos]
    if currentChar > ' ':
      tokenChar = currentChar
      inc scanPos
      return true
    inc scanPos
  result = false

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendAnswer(outputBuffer: var string, minEnergy, minCount: int) =
  outputBuffer.add $minEnergy
  outputBuffer.add ' '
  outputBuffer.add $minCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)

proc ensureGridCapacity(totalCells: int) =
  if edgeMask.len < totalCells:
    edgeMask.setLen(totalCells)
    visitStamp.setLen(totalCells)
    bfsQueue.setLen(totalCells)

proc ensureRowDiffCapacity(totalCells: int) =
  if rowDiff.len < totalCells:
    rowDiff.setLen(totalCells)

proc ensureColDiffCapacity(totalCells: int) =
  if colDiff.len < totalCells:
    colDiff.setLen(totalCells)

proc initBorders(rowCount, colCount: int) =
  let totalCells = rowCount * colCount
  zeroMem(addr(edgeMask[0]), totalCells)
  for colIndex in 0 ..< colCount:
    edgeMask[colIndex] = edgeMask[colIndex] or blockUp
    let bottomCell = totalCells - colCount + colIndex
    edgeMask[bottomCell] = edgeMask[bottomCell] or blockDown
  var rowOffset = 0
  for rowIndex in 0 ..< rowCount:
    edgeMask[rowOffset] = edgeMask[rowOffset] or blockLeft
    let rightCell = rowOffset + colCount - 1
    edgeMask[rightCell] = edgeMask[rightCell] or blockRight
    rowOffset += colCount

proc applyWideAvenueBlocks(rowCount, colCount: int) =
  var rowOffset = 0
  for rowIndex in 0 ..< rowCount:
    var activeCount: int32 = 0
    for colIndex in 0 ..< colCount - 1:
      let cellIndex = rowOffset + colIndex
      activeCount += rowDiff[cellIndex]
      rowDiff[cellIndex] = 0
      if activeCount > 0:
        edgeMask[cellIndex] = edgeMask[cellIndex] or blockRight
        edgeMask[cellIndex + 1] = edgeMask[cellIndex + 1] or blockLeft
    rowDiff[rowOffset + colCount - 1] = 0
    rowOffset += colCount

proc applyWideStreetBlocks(rowCount, colCount: int) =
  for colIndex in 0 ..< colCount:
    colActive[colIndex] = 0
  var rowOffset = 0
  for rowIndex in 0 ..< rowCount - 1:
    for colIndex in 0 ..< colCount:
      let cellIndex = rowOffset + colIndex
      colActive[colIndex] += colDiff[cellIndex]
      colDiff[cellIndex] = 0
      if colActive[colIndex] > 0:
        edgeMask[cellIndex] = edgeMask[cellIndex] or blockDown
        edgeMask[cellIndex + colCount] = edgeMask[cellIndex + colCount] or blockUp
    rowOffset += colCount
  for colIndex in 0 ..< colCount:
    colDiff[rowOffset + colIndex] = 0

proc solveCase(inputData: string, scanPos: var int,
               initialEnergy, consumeEnergy: int,
               outputBuffer: var string): bool =
  var rowCount = 0
  var colCount = 0
  if not readNextInt(inputData, scanPos, rowCount):
    return false
  if not readNextInt(inputData, scanPos, colCount):
    return false
  let totalCells = rowCount * colCount

  var blockedCount = 0
  if not readNextInt(inputData, scanPos, blockedCount):
    return false

  var canSpread = initialEnergy > 0
  if canSpread:
    ensureGridCapacity(totalCells)
    initBorders(rowCount, colCount)

  var hasWideAvenue = false
  var hasWideStreet = false
  var segType = ' '
  var segIndex = 0
  var segStart = 0
  var segEnd = 0

  for segLoop in 0 ..< blockedCount:
    if not readNextTokenChar(inputData, scanPos, segType):
      return false
    if not readNextInt(inputData, scanPos, segIndex):
      return false
    if not readNextInt(inputData, scanPos, segStart):
      return false
    if not readNextInt(inputData, scanPos, segEnd):
      return false
    if canSpread:
      if segType == 'A':
        if segIndex >= 0 and segIndex < rowCount:
          var leftCol = segStart
          if leftCol < 0:
            leftCol = 0
          var rightCol = segEnd
          if rightCol >= colCount:
            rightCol = colCount - 1
          if leftCol < rightCol:
            let rowOffset = segIndex * colCount
            if rightCol == leftCol + 1:
              let leftCell = rowOffset + leftCol
              edgeMask[leftCell] = edgeMask[leftCell] or blockRight
              edgeMask[leftCell + 1] = edgeMask[leftCell + 1] or blockLeft
            else:
              if not hasWideAvenue:
                ensureRowDiffCapacity(totalCells)
                hasWideAvenue = true
              rowDiff[rowOffset + leftCol] += 1'i32
              rowDiff[rowOffset + rightCol] -= 1'i32
      elif segType == 'S':
        if segIndex >= 0 and segIndex < colCount:
          var topRow = segStart
          if topRow < 0:
            topRow = 0
          var bottomRow = segEnd
          if bottomRow >= rowCount:
            bottomRow = rowCount - 1
          if topRow < bottomRow:
            if bottomRow == topRow + 1:
              let topCell = topRow * colCount + segIndex
              edgeMask[topCell] = edgeMask[topCell] or blockDown
              edgeMask[topCell + colCount] = edgeMask[topCell + colCount] or blockUp
            else:
              if not hasWideStreet:
                ensureColDiffCapacity(totalCells)
                hasWideStreet = true
              colDiff[topRow * colCount + segIndex] += 1'i32
              colDiff[bottomRow * colCount + segIndex] -= 1'i32

  if canSpread:
    if hasWideAvenue:
      applyWideAvenueBlocks(rowCount, colCount)
    if hasWideStreet:
      applyWideStreetBlocks(rowCount, colCount)

  var depositCount = 0
  if not readNextInt(inputData, scanPos, depositCount):
    return false

  if currentStamp == high(int32):
    if visitStamp.len > 0:
      zeroMem(addr(visitStamp[0]), visitStamp.len * sizeof(int32))
    currentStamp = 0
  inc currentStamp

  var queueHead = 0
  var queueTail = 0
  var depRow = 0
  var depCol = 0
  for depLoop in 0 ..< depositCount:
    if not readNextInt(inputData, scanPos, depRow):
      return false
    if not readNextInt(inputData, scanPos, depCol):
      return false
    if canSpread and depRow >= 0 and depRow < rowCount and depCol >= 0 and depCol < colCount:
      let cellIndex = depRow * colCount + depCol
      if visitStamp[cellIndex] != currentStamp:
        visitStamp[cellIndex] = currentStamp
        bfsQueue[queueTail] = int32(cellIndex)
        inc queueTail

  if not canSpread or queueTail == 0:
    appendAnswer(outputBuffer, 0, totalCells)
    return true

  var maxDist = totalCells
  if consumeEnergy > 0:
    maxDist = (initialEnergy - 1) div consumeEnergy

  var currentDist = 0
  var lastLayerCount = queueTail
  let stamp = currentStamp

  while queueHead < queueTail and queueTail < totalCells and
        (consumeEnergy == 0 or currentDist < maxDist):
    let layerEnd = queueTail
    while queueHead < layerEnd:
      let cellIndex = int(bfsQueue[queueHead])
      inc queueHead
      let mask = edgeMask[cellIndex]
      if (mask and blockRight) == 0'u8:
        let nextCell = cellIndex + 1
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockLeft) == 0'u8:
        let nextCell = cellIndex - 1
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockDown) == 0'u8:
        let nextCell = cellIndex + colCount
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockUp) == 0'u8:
        let nextCell = cellIndex - colCount
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
    if queueTail > layerEnd:
      inc currentDist
      lastLayerCount = queueTail - layerEnd

  if queueTail < totalCells:
    appendAnswer(outputBuffer, 0, totalCells - queueTail)
  elif consumeEnergy == 0:
    appendAnswer(outputBuffer, initialEnergy, totalCells)
  else:
    appendAnswer(outputBuffer, initialEnergy - currentDist * consumeEnergy, lastLayerCount)
  result = true

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var initialEnergy = 0
  var consumeEnergy = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while readNextInt(inputData, scanPos, initialEnergy):
    if not readNextInt(inputData, scanPos, consumeEnergy):
      break
    if initialEnergy == 0 and consumeEnergy == 0:
      break
    if not solveCase(inputData, scanPos, initialEnergy, consumeEnergy, outputBuffer):
      break
  flushOutput(outputBuffer)

main()
