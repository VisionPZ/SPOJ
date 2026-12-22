{.push checks: off.}
{.passC: "-O3".}

const modValue: int32 = 1000000007
const maxCols = 5
const rowMaskCount = 1 shl maxCols
const stateCount = 1 shl 13
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const diagShift = 4
const vertShift = 8
const diagMaskLimit: int32 = 15
const maxPlacements = 16

var rowPlacements: array[rowMaskCount, array[maxPlacements, int32]]
var placementCounts: array[rowMaskCount, int32]
var dpWays: array[2, array[stateCount, int32]]
var activeLists: array[2, array[stateCount, int32]]
var seenStamp: array[stateCount, int32]
var stampId: int32 = 0

proc initPlacements() =
  for blockMask in 0 ..< rowMaskCount:
    var count = 1
    rowPlacements[blockMask][0] = 0
    var col = 0
    while col < maxCols:
      if ((blockMask shr col) and 1) == 1:
        inc col
        continue
      var segEnd = col
      while segEnd < maxCols and ((blockMask shr segEnd) and 1) == 0:
        inc segEnd
      let baseCount = count
      for pickCol in col ..< segEnd:
        let pickBit = int32(1 shl pickCol)
        for baseIdx in 0 ..< baseCount:
          rowPlacements[blockMask][count] = rowPlacements[blockMask][baseIdx] or pickBit
          inc count
      col = segEnd
    placementCounts[blockMask] = int32(count)

proc readAllInput(): string =
  var inputData = newStringOfCap(65536)
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc nextBlockMask(inputData: string, scanPos: var int, colCount: int, allColsMask: int32): int32 =
  var blockMask = int32(rowMaskCount - 1) xor allColsMask
  let totalLen = inputData.len
  var col = 0
  while col < colCount and scanPos < totalLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == '#':
      blockMask = blockMask or int32(1 shl col)
      inc col
    elif ch == '.':
      inc col
  result = blockMask

proc solveBoard(inputData: string, scanPos: var int, rowCount: int, colCount: int): int32 =
  let allColsMask = int32((1 shl colCount) - 1)
  let diagMask = int32((1 shl (colCount - 1)) - 1)
  var currentBuf = 0
  var activeLen = 1
  activeLists[0][0] = 0
  dpWays[0][0] = 1
  for rowIdx in 0 ..< rowCount:
    let blockMask = nextBlockMask(inputData, scanPos, colCount, allColsMask)
    let freeMask = int32(rowMaskCount - 1) xor blockMask
    let drFreeMask = freeMask shr 1
    let pCount = int(placementCounts[blockMask])
    let nextBuf = 1 - currentBuf
    var nextLen = 0
    inc stampId
    for idx in 0 ..< activeLen:
      let state = activeLists[currentBuf][idx]
      let ways = dpWays[currentBuf][state]
      dpWays[currentBuf][state] = 0
      let downRight = (state and diagMaskLimit) and drFreeMask
      let downLeft = ((state shr diagShift) and diagMaskLimit) and freeMask
      let vert = (state shr vertShift) and freeMask
      let downRightAtCol = downRight shl 1
      let attacked = vert or downLeft or downRightAtCol
      for pIdx in 0 ..< pCount:
        let queenMask = rowPlacements[blockMask][pIdx]
        if (queenMask and attacked) == 0:
          let nextVert = vert or queenMask
          let nextDownLeft = (downLeft or queenMask) shr 1
          let nextDownRight = (downRightAtCol or queenMask) and diagMask
          let nextState = (nextVert shl vertShift) or (nextDownLeft shl diagShift) or nextDownRight
          if seenStamp[nextState] != stampId:
            seenStamp[nextState] = stampId
            activeLists[nextBuf][nextLen] = nextState
            inc nextLen
            dpWays[nextBuf][nextState] = ways
          else:
            var updated = dpWays[nextBuf][nextState] + ways
            if updated >= modValue:
              updated = updated - modValue
            dpWays[nextBuf][nextState] = updated
    currentBuf = nextBuf
    activeLen = nextLen
  var totalWays: int32 = 0
  for idx in 0 ..< activeLen:
    let state = activeLists[currentBuf][idx]
    var updated = totalWays + dpWays[currentBuf][state]
    if updated >= modValue:
      updated = updated - modValue
    totalWays = updated
    dpWays[currentBuf][state] = 0
  if totalWays == 0:
    totalWays = modValue - 1
  else:
    dec totalWays
  result = totalWays

proc main() =
  initPlacements()
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< testCount:
    let rowCount = nextInt(inputData, scanPos)
    let colCount = nextInt(inputData, scanPos)
    let answer = solveBoard(inputData, scanPos, rowCount, colCount)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
