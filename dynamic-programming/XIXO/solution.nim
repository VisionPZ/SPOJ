{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57

proc readAllInput(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == buffer.len:
      buffer.setLen(buffer.len * 2)
    let gotBytes = stdin.readBuffer(addr buffer[totalBytes], buffer.len - totalBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  buffer.setLen(totalBytes)
  return buffer

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    scanPos += 1
  var parsedValue = 0
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + (byteVal - firstDigitValue)
    scanPos += 1
  return parsedValue

proc canPartition(colPrefix: seq[int32], rowPrefix: seq[int64],
                  rowCount, colCount, needStrips, needPieces: int,
                  targetChips: int64): bool =
  let minStripChips = targetChips * int64(needPieces)
  let totalChips = rowPrefix[rowCount]
  var startRow = 0
  var startOffset = 0
  var stripCount = 0
  for rowIndex in 0 ..< rowCount:
    let remainingStrips = int64(needStrips - stripCount)
    if totalChips - rowPrefix[startRow] < minStripChips * remainingStrips:
      return false
    let nextRow = rowIndex + 1
    if rowPrefix[nextRow] - rowPrefix[startRow] < minStripChips:
      continue
    let nextOffset = nextRow * colCount
    var pieceCount = 0
    var pieceSum: int64 = 0
    for colIndex in 0 ..< colCount:
      pieceSum += int64(colPrefix[nextOffset + colIndex] - colPrefix[startOffset + colIndex])
      if pieceSum >= targetChips:
        pieceCount += 1
        pieceSum = 0
        if pieceCount == needPieces:
          stripCount += 1
          if stripCount == needStrips:
            return true
          startRow = nextRow
          startOffset = nextOffset
          break
  return false

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let rowCount = nextInt(inputData, scanPos)
  let colCount = nextInt(inputData, scanPos)
  let needStrips = nextInt(inputData, scanPos)
  let needPieces = nextInt(inputData, scanPos)
  var colPrefix = newSeq[int32]((rowCount + 1) * colCount)
  var rowPrefix = newSeq[int64](rowCount + 1)
  for rowIndex in 0 ..< rowCount:
    let prevOffset = rowIndex * colCount
    let currOffset = prevOffset + colCount
    var rowSum: int64 = 0
    for colIndex in 0 ..< colCount:
      let cellChips = nextInt(inputData, scanPos)
      colPrefix[currOffset + colIndex] = colPrefix[prevOffset + colIndex] + int32(cellChips)
      rowSum += int64(cellChips)
    rowPrefix[rowIndex + 1] = rowPrefix[rowIndex] + rowSum
  let totalChips = rowPrefix[rowCount]
  var lowChips: int64 = 0
  var highChips: int64 = totalChips div (int64(needStrips) * int64(needPieces))
  while lowChips < highChips:
    let midChips = (lowChips + highChips + 1) div 2
    if canPartition(colPrefix, rowPrefix, rowCount, colCount, needStrips, needPieces, midChips):
      lowChips = midChips
    else:
      highChips = midChips - 1
  var outputBuffer = newStringOfCap(32)
  outputBuffer.add($lowChips)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
