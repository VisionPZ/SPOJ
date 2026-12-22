{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const wordBits = 64
const flushBlockBytes = 1 shl 18

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  let chemistCount = nextInt()
  let mixtureCount = nextInt()
  if chemistCount == 0 and mixtureCount == 0:
    break
  let rowWords = (chemistCount + wordBits - 1) div wordBits
  var columnRows = newSeq[seq[uint64]](mixtureCount)
  for columnIndex in 0..<mixtureCount:
    columnRows[columnIndex] = newSeq[uint64](rowWords)
  var rowTotal = newSeq[int](chemistCount)
  for rowIndex in 0..<chemistCount:
    var readColumns = 0
    while readColumns < mixtureCount and scanPos < inputData.len:
      while scanPos < inputData.len and inputData[scanPos] != '0' and inputData[scanPos] != '1':
        inc scanPos
      if scanPos >= inputData.len:
        break
      if inputData[scanPos] == '1':
        columnRows[readColumns][rowIndex div wordBits] =
          columnRows[readColumns][rowIndex div wordBits] or
          (1'u64 shl (rowIndex mod wordBits))
        inc rowTotal[rowIndex]
      inc scanPos
      inc readColumns
  var usedColumn = newSeq[bool](mixtureCount)
  var placedInRow = newSeq[int](chemistCount)
  var answer = newSeq[int](mixtureCount)
  var solved = false
  var pendingRows = newSeq[uint64](rowWords)

  proc feasibleAhead(): bool =
    var pendingCount = 0
    for wordIndex in 0..<rowWords:
      pendingRows[wordIndex] = 0
    for rowIndex in 0..<chemistCount:
      if placedInRow[rowIndex] > 0 and placedInRow[rowIndex] < rowTotal[rowIndex] and
          rowTotal[rowIndex] - placedInRow[rowIndex] >= 2:
        pendingRows[rowIndex div wordBits] =
          pendingRows[rowIndex div wordBits] or (1'u64 shl (rowIndex mod wordBits))
        inc pendingCount
    if pendingCount == 0:
      return true
    for columnIndex in 0..<mixtureCount:
      if usedColumn[columnIndex]:
        continue
      var containsAll = true
      for wordIndex in 0..<rowWords:
        if (columnRows[columnIndex][wordIndex] and pendingRows[wordIndex]) != pendingRows[wordIndex]:
          containsAll = false
          break
      if containsAll:
        return true
    false

  proc search(position: int) =
    if solved:
      return
    if position == mixtureCount:
      solved = true
      return
    for columnIndex in 0..<mixtureCount:
      if solved:
        return
      if usedColumn[columnIndex]:
        continue
      var fits = true
      for rowIndex in 0..<chemistCount:
        if (columnRows[columnIndex][rowIndex div wordBits] and
            (1'u64 shl (rowIndex mod wordBits))) == 0'u64:
          if placedInRow[rowIndex] > 0 and placedInRow[rowIndex] < rowTotal[rowIndex]:
            fits = false
            break
      if not fits:
        continue
      usedColumn[columnIndex] = true
      for rowIndex in 0..<chemistCount:
        if (columnRows[columnIndex][rowIndex div wordBits] and
            (1'u64 shl (rowIndex mod wordBits))) != 0'u64:
          inc placedInRow[rowIndex]
      answer[position] = columnIndex
      if feasibleAhead():
        search(position + 1)
      if solved:
        return
      for rowIndex in 0..<chemistCount:
        if (columnRows[columnIndex][rowIndex div wordBits] and
            (1'u64 shl (rowIndex mod wordBits))) != 0'u64:
          dec placedInRow[rowIndex]
      usedColumn[columnIndex] = false

  search(0)
  var answerLine = ""
  for position in 0..<mixtureCount:
    if position > 0:
      answerLine.add ' '
    answerLine.add $(answer[position] + 1)
  outputBuffer.add answerLine
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
flushOutput()
