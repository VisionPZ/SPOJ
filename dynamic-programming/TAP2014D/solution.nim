{.push checks: off.}
{.passC: "-O3".}
{.passL: "-lm".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const maxBoardSize = 8
const maxDoubleRows = maxBoardSize * 2
const maxMaskCount = 1 shl maxBoardSize
const formatBufferSize = 32

proc cLog1p(value: cdouble): cdouble {.importc: "log1p", header: "<math.h>".}
proc cExpm1(value: cdouble): cdouble {.importc: "expm1", header: "<math.h>".}
proc cExp(value: cdouble): cdouble {.importc: "exp", header: "<math.h>".}
proc cPow(base, exponent: cdouble): cdouble {.importc: "pow", header: "<math.h>".}
proc cSnprintf(dest: cstring, size: culong, format: cstring): cint {.importc: "snprintf", header: "<stdio.h>", varargs.}

type GridBuffer = array[maxDoubleRows, array[maxBoardSize, uint8]]

proc readAllInput(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + readChunkBytes)
    let bytesRead = readBuffer(stdin, addr result[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue

proc solveBoard(
  grid: var GridBuffer,
  rowCount: int,
  colCount: int
): tuple[waysCount: int64, verticalSum: int64] =
  let maskCount = 1 shl colCount
  let topBit = 1 shl (colCount - 1)
  var waysTable: array[2, array[maxMaskCount, int64]]
  var vertTable: array[2, array[maxMaskCount, int64]]
  var currIdx = 0
  waysTable[currIdx][0] = 1'i64
  for rowIdx in 0 ..< rowCount:
    for colIdx in 0 ..< colCount:
      let nextIdx = currIdx xor 1
      for mask in 0 ..< maskCount:
        waysTable[nextIdx][mask] = 0'i64
        vertTable[nextIdx][mask] = 0'i64
      let isOccupied = grid[rowIdx][colIdx] != 0'u8
      let canRight = (colIdx + 1 < colCount) and (grid[rowIdx][colIdx + 1] == 0'u8)
      let canDown = (rowIdx + 1 < rowCount) and (grid[rowIdx + 1][colIdx] == 0'u8)
      for mask in 0 ..< maskCount:
        let currWays = waysTable[currIdx][mask]
        if currWays == 0'i64:
          continue
        let currVert = vertTable[currIdx][mask]
        let cellFilled = (mask and 1) != 0
        if cellFilled or isOccupied:
          if not (cellFilled and isOccupied):
            let nextMask = mask shr 1
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert
        else:
          if canRight and (mask and 2) == 0:
            let nextMask = (mask shr 1) or 1
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert
          if canDown:
            let nextMask = (mask shr 1) or topBit
            waysTable[nextIdx][nextMask] += currWays
            vertTable[nextIdx][nextMask] += currVert + currWays
      currIdx = nextIdx
  return (waysTable[currIdx][0], vertTable[currIdx][0])

proc evalOrderFraction(
  stayHoriz: float64,
  horizToVert: float64,
  vertToHoriz: float64,
  stayVert: float64,
  orderCount: int
): tuple[horizFrac: float64, vertFrac: float64] =
  if orderCount == 0:
    return (0.0, 1.0)
  if orderCount == 1:
    return (horizToVert, stayVert)
  let sumFlip = horizToVert + vertToHoriz
  let sumStay = stayHoriz + stayVert
  if sumFlip == 0.0:
    return (0.0, 1.0)
  if sumStay == 0.0:
    if (orderCount and 1) == 0:
      return (0.0, 1.0)
    return (1.0, 0.0)
  if sumFlip <= 0.5:
    let exponentVal = float64(orderCount) * cLog1p(-sumFlip)
    let eigenPower = cExp(exponentVal)
    let oneMinusPower = -cExpm1(exponentVal)
    let horizFrac = horizToVert * (oneMinusPower / sumFlip)
    return (horizFrac, horizFrac + eigenPower)
  if sumStay <= 0.5:
    let evenOrder = orderCount - (orderCount and 1)
    var horizFrac = 0.0
    var vertFrac = 1.0
    if evenOrder > 0:
      let exponentVal = float64(evenOrder) * cLog1p(-sumStay)
      let absPower = cExp(exponentVal)
      let oneMinusPower = -cExpm1(exponentVal)
      horizFrac = horizToVert * (oneMinusPower / sumFlip)
      vertFrac = horizFrac + absPower
    if (orderCount and 1) != 0:
      let nextHoriz = stayHoriz * horizFrac + horizToVert * vertFrac
      let nextVert = vertToHoriz * horizFrac + stayVert * vertFrac
      horizFrac = nextHoriz
      vertFrac = nextVert
    return (horizFrac, vertFrac)
  let eigenVal = stayVert - horizToVert
  let eigenPower = if orderCount >= 64: 0.0 else: cPow(eigenVal, float64(orderCount))
  let horizFrac = horizToVert * (1.0 - eigenPower) / sumFlip
  let vertFrac = (horizToVert + vertToHoriz * eigenPower) / sumFlip
  return (horizFrac, vertFrac)

proc appendFormattedFive(outputBuffer: var string, value: float64) =
  var formatBuffer: array[formatBufferSize, char]
  let writtenLen = int(cSnprintf(cast[cstring](addr formatBuffer[0]), culong(formatBufferSize), "%.5f", cdouble(value)))
  for idx in 0 ..< writtenLen:
    outputBuffer.add(formatBuffer[idx])
  outputBuffer.add('\n')

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var baseGrid: GridBuffer
  var vertGrid: GridBuffer
  var horizTransGrid: GridBuffer
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< testCount:
    let boardSize = nextInt(inputData, scanPos)
    let orderCount = nextInt(inputData, scanPos)
    var freeCount = 0
    for rowIdx in 0 ..< boardSize:
      for colIdx in 0 ..< boardSize:
        let cellVal = uint8(nextInt(inputData, scanPos))
        baseGrid[rowIdx][colIdx] = cellVal
        vertGrid[rowIdx][colIdx] = cellVal
        vertGrid[rowIdx + boardSize][colIdx] = cellVal
        horizTransGrid[colIdx][rowIdx] = cellVal
        horizTransGrid[colIdx + boardSize][rowIdx] = cellVal
        if cellVal == 0'u8:
          inc(freeCount)
    let baseDominoCount = int64(freeCount shr 1)
    let pairDominoCount = int64(freeCount)
    let baseRes = solveBoard(baseGrid, boardSize, boardSize)
    let baseTotal = baseRes.waysCount * baseDominoCount
    let baseVertProb = float64(baseRes.verticalSum) / float64(baseTotal)
    let baseHorizProb = float64(baseTotal - baseRes.verticalSum) / float64(baseTotal)
    var answer = baseVertProb
    if orderCount > 0:
      let vertRes = solveBoard(vertGrid, boardSize * 2, boardSize)
      let horizTransRes = solveBoard(horizTransGrid, boardSize * 2, boardSize)
      let vertTotal = vertRes.waysCount * pairDominoCount
      let horizTotal = horizTransRes.waysCount * pairDominoCount
      let stayHoriz = float64(horizTransRes.verticalSum) / float64(horizTotal)
      let horizToVert = float64(horizTotal - horizTransRes.verticalSum) / float64(horizTotal)
      let vertToHoriz = float64(vertTotal - vertRes.verticalSum) / float64(vertTotal)
      let stayVert = float64(vertRes.verticalSum) / float64(vertTotal)
      let orderFrac = evalOrderFraction(stayHoriz, horizToVert, vertToHoriz, stayVert, orderCount)
      answer = baseHorizProb * orderFrac.horizFrac + baseVertProb * orderFrac.vertFrac
    appendFormattedFive(outputBuffer, answer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
