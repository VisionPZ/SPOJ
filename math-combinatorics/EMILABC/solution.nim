{.push checks: off.}
{.passC: "-O3".}

const
  inputChunkBytes = 1 shl 16
  inputReserveBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48

proc readAllInput(): string =
  var chunkBuffer = newString(inputChunkBytes)
  result = newStringOfCap(inputReserveBytes)
  while true:
    let readBytes = readBuffer(stdin, addr chunkBuffer[0], chunkBuffer.len)
    if readBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + readBytes)
    copyMem(addr result[prevLen], addr chunkBuffer[0], readBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  parsedValue

proc findLargestPyramid(inputData: string): int =
  var scanPos = 0
  let rowCount = nextInt(inputData, scanPos)
  let colCount = nextInt(inputData, scanPos)
  let stride = colCount + 2
  var levelGrid = newSeq[int]((rowCount + 2) * stride)
  for row in 1..rowCount:
    let currRow = row * stride
    for col in 1..colCount:
      levelGrid[currRow + col] = nextInt(inputData, scanPos)
  for row in 1..rowCount:
    let prevRow = (row - 1) * stride
    let currRow = row * stride
    for col in 1..colCount:
      var best = levelGrid[currRow + col]
      let northWest = levelGrid[prevRow + col - 1] + 1
      if northWest < best:
        best = northWest
      let north = levelGrid[prevRow + col] + 1
      if north < best:
        best = north
      let northEast = levelGrid[prevRow + col + 1] + 1
      if northEast < best:
        best = northEast
      levelGrid[currRow + col] = best
  for row in countdown(rowCount, 1):
    let nextRow = (row + 1) * stride
    let currRow = row * stride
    for col in 1..colCount:
      var best = levelGrid[currRow + col]
      let southWest = levelGrid[nextRow + col - 1] + 1
      if southWest < best:
        best = southWest
      let south = levelGrid[nextRow + col] + 1
      if south < best:
        best = south
      let southEast = levelGrid[nextRow + col + 1] + 1
      if southEast < best:
        best = southEast
      levelGrid[currRow + col] = best
  for col in 1..colCount:
    let prevCol = col - 1
    for row in 1..rowCount:
      let currRow = row * stride
      var best = levelGrid[currRow + col]
      let northWest = levelGrid[currRow - stride + prevCol] + 1
      if northWest < best:
        best = northWest
      let west = levelGrid[currRow + prevCol] + 1
      if west < best:
        best = west
      let southWest = levelGrid[currRow + stride + prevCol] + 1
      if southWest < best:
        best = southWest
      levelGrid[currRow + col] = best
  for col in countdown(colCount, 1):
    let nextCol = col + 1
    for row in 1..rowCount:
      let currRow = row * stride
      var best = levelGrid[currRow + col]
      let northEast = levelGrid[currRow - stride + nextCol] + 1
      if northEast < best:
        best = northEast
      let east = levelGrid[currRow + nextCol] + 1
      if east < best:
        best = east
      let southEast = levelGrid[currRow + stride + nextCol] + 1
      if southEast < best:
        best = southEast
      levelGrid[currRow + col] = best
  var bestLevel = 0
  for row in 1..rowCount:
    let currRow = row * stride
    for col in 1..colCount:
      let cellLevel = levelGrid[currRow + col]
      if cellLevel > bestLevel:
        bestLevel = cellLevel
  bestLevel

let inputData = readAllInput()
let answerLevel = findLargestPyramid(inputData)
var outputBuffer = newStringOfCap(flushBlockBytes)
outputBuffer.add($answerLevel)
outputBuffer.add('\n')
if outputBuffer.len >= flushBlockBytes:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
if outputBuffer.len > 0:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
