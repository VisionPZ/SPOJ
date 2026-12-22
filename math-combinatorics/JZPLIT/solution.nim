{.push checks: off.}
{.passC: "-O3".}

const
  digitZeroByte = 48
  digitNineByte = 57
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  initialInputBytes = (1 shl 20) + 64

proc readAllStdin(): string =
  var inputData = newString(initialInputBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)
  result = inputData

proc nextInt(inputData: string, scanPos: var int, totalBytes: int): int =
  while scanPos < totalBytes and int(inputData[scanPos]) < digitZeroByte:
    inc scanPos
  var value = 0
  while scanPos < totalBytes:
    let byteValue = int(inputData[scanPos])
    if byteValue < digitZeroByte or byteValue > digitNineByte:
      break
    value = value * 10 + (byteValue - digitZeroByte)
    inc scanPos
  result = value

proc solvePuzzle() =
  let inputData = readAllStdin()
  let totalBytes = inputData.len
  var scanPos = 0
  let rowCount = nextInt(inputData, scanPos, totalBytes)
  let colCount = nextInt(inputData, scanPos, totalBytes)
  if rowCount <= 0 or colCount <= 0:
    return
  let totalCells = rowCount * colCount
  var grid = newSeq[uint8](totalCells)
  var rowParity = newSeq[uint8](rowCount)
  var colParity = newSeq[uint8](colCount)
  var cellIndex = 0
  for rowIndex in 0 ..< rowCount:
    var rowXor = 0'u8
    for colIndex in 0 ..< colCount:
      while scanPos < totalBytes and uint8(inputData[scanPos]) < uint8(digitZeroByte):
        inc scanPos
      let cellByte = uint8(inputData[scanPos])
      inc scanPos
      grid[cellIndex] = cellByte
      inc cellIndex
      let cellBit = cellByte and 1'u8
      rowXor = rowXor xor cellBit
      colParity[colIndex] = colParity[colIndex] xor cellBit
    rowParity[rowIndex] = rowXor
  let rowsEven = (rowCount and 1) == 0
  let colsEven = (colCount and 1) == 0
  if rowsEven and not colsEven:
    rowParity[0] = 0'u8
  elif not rowsEven and colsEven:
    colParity[0] = 0'u8
  var outputBuffer = newString(flushBlockBytes)
  var writePos = 0
  for rowIndex in 0 ..< rowCount:
    if writePos + colCount + 1 > flushBlockBytes:
      discard writeBuffer(stdout, addr outputBuffer[0], writePos)
      writePos = 0
    let rowOffset = rowIndex * colCount
    let rowMask = rowParity[rowIndex]
    for colIndex in 0 ..< colCount:
      outputBuffer[writePos] = char(grid[rowOffset + colIndex] xor rowMask xor colParity[colIndex])
      inc writePos
    outputBuffer[writePos] = '\n'
    inc writePos
  if writePos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], writePos)

solvePuzzle()
