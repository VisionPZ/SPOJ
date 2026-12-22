{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const asciiZero = 48
const maxOpenCells = 64
const knightMoveCount = 8
const knightRowStep: array[knightMoveCount, int] = [-2, -2, -1, -1, 1, 1, 2, 2]
const knightColStep: array[knightMoveCount, int] = [-1, 1, -2, 2, -2, 2, -1, 1]

proc popCount64(bits: uint64): int {.importc: "__builtin_popcountll", nodecl.}

proc readStdinBulk(): string =
  var buffer = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLen = buffer.len
    buffer.setLen(oldLen + bytesRead)
    copyMem(addr buffer[oldLen], addr chunk[0], bytesRead)
  buffer

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= asciiZero and code <= asciiZero + 9:
      break
    inc scanPos
  var parsed = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - asciiZero
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10 + digit
    inc scanPos
  parsed

proc nextGridCell(inputData: string, scanPos: var int): char =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == '.' or ch == '#':
      return ch
  '#'

proc flushOutput(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendIntLine(outputBuffer: var string, value: int) =
  if value == 0:
    outputBuffer.add('0')
    outputBuffer.add('\n')
    flushOutput(outputBuffer, false)
    return
  var digits: array[24, char]
  var remaining = value
  var digitCount = 0
  while remaining > 0:
    let quotient = remaining div 10
    let digit = remaining - quotient * 10
    digits[digitCount] = chr(asciiZero + digit)
    inc digitCount
    remaining = quotient
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digits[digitCount])
  outputBuffer.add('\n')
  flushOutput(outputBuffer, false)

proc isKnightAttack(rowA, colA, rowB, colB: int): bool {.inline.} =
  let rowDiff = rowA - rowB
  let colDiff = colA - colB
  for moveIdx in 0 ..< knightMoveCount:
    if rowDiff == knightRowStep[moveIdx] and colDiff == knightColStep[moveIdx]:
      return true
  false

proc searchBestPlacement(vertexIdx, chosenCount: int, blockedMask: uint64,
                         openCount: int, closedAdj: var array[maxOpenCells, uint64],
                         bestTotal: var int) =
  let freeCount = openCount - popCount64(blockedMask)
  if freeCount < chosenCount - 1:
    return
  if freeCount >= chosenCount:
    let candidate = chosenCount + chosenCount
    if candidate > bestTotal:
      bestTotal = candidate
  else:
    let candidate = chosenCount + chosenCount - 1
    if candidate > bestTotal:
      bestTotal = candidate
  if vertexIdx == openCount:
    return
  let remaining = openCount - vertexIdx
  let maxByChosen = (chosenCount + remaining) * 2
  let maxByFree = freeCount * 2 + 1
  let upperBound = if maxByChosen < maxByFree: maxByChosen else: maxByFree
  if upperBound <= bestTotal:
    return
  searchBestPlacement(vertexIdx + 1, chosenCount + 1,
                      blockedMask or closedAdj[vertexIdx],
                      openCount, closedAdj, bestTotal)
  searchBestPlacement(vertexIdx + 1, chosenCount, blockedMask,
                      openCount, closedAdj, bestTotal)

proc solveGrid(rowCount, colCount: int, inputData: string, scanPos: var int): int =
  var openRows: array[maxOpenCells, int]
  var openCols: array[maxOpenCells, int]
  var openCount = 0
  for rowIdx in 0 ..< rowCount:
    for colIdx in 0 ..< colCount:
      let cell = nextGridCell(inputData, scanPos)
      if cell == '.':
        openRows[openCount] = rowIdx
        openCols[openCount] = colIdx
        inc openCount
  if openCount == 0:
    return 0
  var closedAdj: array[maxOpenCells, uint64]
  for firstIdx in 0 ..< openCount:
    var mask = 1'u64 shl firstIdx
    for secondIdx in 0 ..< openCount:
      if firstIdx != secondIdx and isKnightAttack(openRows[firstIdx], openCols[firstIdx],
                                                  openRows[secondIdx], openCols[secondIdx]):
        mask = mask or (1'u64 shl secondIdx)
    closedAdj[firstIdx] = mask
  var bestTotal = 0
  searchBestPlacement(0, 0, 0'u64, openCount, closedAdj, bestTotal)
  bestTotal

proc main() =
  let inputData = readStdinBulk()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes * 2)
  for caseIdx in 0 ..< testCount:
    let rowCount = nextInt(inputData, scanPos)
    let colCount = nextInt(inputData, scanPos)
    let answer = solveGrid(rowCount, colCount, inputData, scanPos)
    appendIntLine(outputBuffer, answer)
  flushOutput(outputBuffer, true)

main()
