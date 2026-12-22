{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  zeroCharCode = 48
  oneCharCode = 49

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc readGrid(inputData: string, scanPos: var int, gridSize: int): seq[uint8] =
  let totalLen = inputData.len
  let totalCells = gridSize * gridSize
  var grid = newSeq[uint8](totalCells)
  var writePos = 0
  while writePos < totalCells and scanPos < totalLen:
    let charCode = ord(inputData[scanPos])
    inc scanPos
    if charCode == zeroCharCode:
      grid[writePos] = 0'u8
      inc writePos
    elif charCode == oneCharCode:
      grid[writePos] = 1'u8
      inc writePos
  result = grid

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendLine(outputBuffer: var string, value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)

proc countPlusses(grid: seq[uint8], gridSize: int): int64 =
  if gridSize < 3:
    return 0'i64
  let totalCells = gridSize * gridSize
  let lastInner = gridSize - 1
  let rowBufLen = gridSize + 2
  var bestRadius = newSeq[int16](totalCells)
  var prevZeroRow = newSeq[int16](rowBufLen)
  var currZeroRow = newSeq[int16](rowBufLen)
  var verticalRun = newSeq[int16](gridSize)

  for row in 0 ..< gridSize:
    let rowOffset = row * gridSize
    var leftRun = 0
    currZeroRow[0] = 0
    for col in 0 ..< gridSize:
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        verticalRun[col] = 0
        leftRun = 0
        var sideLen = int(prevZeroRow[bufCol])
        let leftZero = int(currZeroRow[bufCol - 1])
        let diagZero = int(prevZeroRow[bufCol - 1])
        if leftZero < sideLen:
          sideLen = leftZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        let upCount = int(verticalRun[col]) + 1
        verticalRun[col] = int16(upCount)
        inc leftRun
        currZeroRow[bufCol] = 0
        if row > 0 and row < lastInner and col > 0 and col < lastInner:
          var limit = upCount - 1
          let leftLimit = leftRun - 1
          let quadLimit = int(prevZeroRow[bufCol - 1])
          if leftLimit < limit:
            limit = leftLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)

  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  for row in 0 ..< gridSize:
    let rowOffset = row * gridSize
    var rightRun = 0
    currZeroRow[gridSize + 1] = 0
    for col in countdown(lastInner, 0):
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        rightRun = 0
        var sideLen = int(prevZeroRow[bufCol])
        let rightZero = int(currZeroRow[bufCol + 1])
        let diagZero = int(prevZeroRow[bufCol + 1])
        if rightZero < sideLen:
          sideLen = rightZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        inc rightRun
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let rightLimit = rightRun - 1
          let quadLimit = int(prevZeroRow[bufCol + 1])
          if rightLimit < limit:
            limit = rightLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)

  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  for clearCol in 0 ..< gridSize:
    verticalRun[clearCol] = 0
  for row in countdown(lastInner, 0):
    let rowOffset = row * gridSize
    currZeroRow[0] = 0
    for col in 0 ..< gridSize:
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        verticalRun[col] = 0
        var sideLen = int(prevZeroRow[bufCol])
        let leftZero = int(currZeroRow[bufCol - 1])
        let diagZero = int(prevZeroRow[bufCol - 1])
        if leftZero < sideLen:
          sideLen = leftZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        let downCount = int(verticalRun[col]) + 1
        verticalRun[col] = int16(downCount)
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let downLimit = downCount - 1
          let quadLimit = int(prevZeroRow[bufCol - 1])
          if downLimit < limit:
            limit = downLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)

  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  var totalPlusses = 0'i64
  for row in countdown(lastInner, 0):
    let rowOffset = row * gridSize
    currZeroRow[gridSize + 1] = 0
    for col in countdown(lastInner, 0):
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        var sideLen = int(prevZeroRow[bufCol])
        let rightZero = int(currZeroRow[bufCol + 1])
        let diagZero = int(prevZeroRow[bufCol + 1])
        if rightZero < sideLen:
          sideLen = rightZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let quadLimit = int(prevZeroRow[bufCol + 1])
          if quadLimit < limit:
            limit = quadLimit
          totalPlusses = totalPlusses + int64(limit)
    swap(prevZeroRow, currZeroRow)
  result = totalPlusses

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let gridSize = nextInt(inputData, scanPos)
  let grid = readGrid(inputData, scanPos, gridSize)
  let answer = countPlusses(grid, gridSize)
  var outputBuffer = newString(0)
  appendLine(outputBuffer, answer)
  flushOutput(outputBuffer)

solve()
