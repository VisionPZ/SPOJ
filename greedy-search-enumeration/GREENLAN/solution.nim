import bitops

{.passC: "-O3".}
{.push checks: off, stackTrace: off, lineTrace: off.}

const maxLandSize = 300
const maskWordCount = (maxLandSize + 2 + 63) div 64
const flushBlockBytes = 1 shl 17

type LineMask = array[maskWordCount, uint64]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, position: var int): int =
  while position < data.len and (data[position] < '0' or data[position] > '9'):
    inc position
  var value = 0
  while position < data.len and data[position] >= '0' and data[position] <= '9':
    value = value * 10 + int(data[position]) - 48
    inc position
  return value

proc readRow(data: string, position: var int, row: var string, base: int, width: int) =
  while position < data.len and data[position] <= ' ':
    inc position
  for column in 0 ..< width:
    row[base + column] = data[position + column]
  position += width

proc isSet(mask: LineMask, index: int): bool {.inline.} =
  return ((mask[index shr 6] shr (index and 63)) and 1'u64) != 0'u64

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc countBand(horizontal: LineMask, vertical: LineMask, landSize: int): int64 =
  let lastColumn = landSize - 1
  let lastWord = lastColumn shr 6
  let tailBits = (lastColumn and 63) + 1
  var tailMask = not 0'u64
  if tailBits < 64:
    tailMask = (1'u64 shl tailBits) - 1'u64
  var countedBefore = 0
  var runBase = 0
  var total: int64 = 0
  for word in 0 .. lastWord:
    let rawVertical = vertical[word]
    let wordVertical = if word == lastWord: rawVertical and tailMask else: rawVertical
    let wordCount = int(countSetBits(wordVertical))
    var zeroBits = (not horizontal[word]) and
      (if word == lastWord: tailMask else: not 0'u64)
    while zeroBits != 0'u64:
      let bit = int(countTrailingZeroBits(zeroBits))
      var runCount = wordCount
      if bit < 63:
        runCount = int(countSetBits(wordVertical and ((1'u64 shl (bit + 1)) - 1'u64)))
      let lines = countedBefore + runCount - runBase
      total += int64(lines * (lines - 1)) div 2
      runBase = countedBefore + runCount
      zeroBits = zeroBits and (zeroBits - 1'u64)
    countedBefore += wordCount
  var closeLine = 0
  if isSet(vertical, landSize):
    closeLine = 1
  let lines = countedBefore + closeLine - runBase
  total += int64(lines * (lines - 1)) div 2
  return total

proc solveCase(rows: string, landSize: int): int64 =
  var lakeCell = newSeq[uint8](landSize * landSize)
  var lakeCount = 0
  for row in 0 ..< landSize:
    for column in 0 ..< landSize:
      if rows[row * landSize + column] == 'X':
        lakeCell[row * landSize + column] = 1
        inc lakeCount
  if lakeCount == 0:
    let halfPairs = int64(landSize) * int64(landSize + 1) div 2
    return halfPairs * halfPairs
  var horizontalFree = newSeq[LineMask](landSize + 1)
  for line in 0 .. landSize:
    for word in 0 ..< maskWordCount:
      horizontalFree[line][word] = 0'u64
    for column in 0 ..< landSize:
      let above = if line > 0: lakeCell[(line - 1) * landSize + column] else: 0'u8
      let below = if line < landSize: lakeCell[line * landSize + column] else: 0'u8
      if (above or below) == 0:
        horizontalFree[line][column shr 6] =
          horizontalFree[line][column shr 6] or (1'u64 shl (column and 63))
  var verticalFree = newSeq[LineMask](landSize)
  for row in 0 ..< landSize:
    for word in 0 ..< maskWordCount:
      verticalFree[row][word] = 0'u64
    for line in 0 .. landSize:
      let left = if line > 0: lakeCell[row * landSize + line - 1] else: 0'u8
      let right = if line < landSize: lakeCell[row * landSize + line] else: 0'u8
      if (left or right) == 0:
        verticalFree[row][line shr 6] =
          verticalFree[row][line shr 6] or (1'u64 shl (line and 63))
  var validMask: LineMask
  for word in 0 ..< maskWordCount:
    validMask[word] = 0'u64
  for line in 0 .. landSize:
    validMask[line shr 6] = validMask[line shr 6] or (1'u64 shl (line and 63))
  var columnMask: LineMask
  var horizontal: LineMask
  var runId = newSeq[int16](landSize + 1)
  var runLines = newSeq[int16](landSize + 2)
  var total: int64 = 0
  for top in 0 ..< landSize:
    for word in 0 ..< maskWordCount:
      horizontal[word] = horizontalFree[top][word] and horizontalFree[top + 1][word]
      columnMask[word] = verticalFree[top][word]
    var cleanColumns = 0
    for word in 0 ..< maskWordCount:
      cleanColumns += int(countSetBits(columnMask[word] and validMask[word]))
    var stable = true
    for line in top + 2 .. landSize:
      for word in 0 ..< maskWordCount:
        if ((horizontalFree[line][word] xor horizontalFree[top + 1][word]) and
            horizontalFree[top][word]) != 0'u64:
          stable = false
    var runTotal: int64 = 0
    if stable:
      var runCount = 0
      var openRun = -1
      for column in 0 .. landSize:
        let columnFree = column < landSize and isSet(horizontal, column)
        if columnFree:
          if openRun < 0:
            runLines[runCount] = 0
            openRun = runCount
            inc runCount
          runId[column] = int16(openRun)
          if isSet(columnMask, column):
            inc runLines[openRun]
        else:
          if openRun < 0:
            runLines[runCount] = 0
            openRun = runCount
            inc runCount
          runId[column] = int16(openRun)
          if isSet(columnMask, column):
            inc runLines[openRun]
          openRun = -1
      for run in 0 ..< runCount:
        let lines = int(runLines[run])
        runTotal += int64(lines * (lines - 1)) div 2
    for bottom in top ..< landSize:
      let bandCount = if stable: runTotal else: countBand(horizontal, columnMask, landSize)
      total += bandCount
      if bottom == landSize - 1:
        break
      var lostMask: LineMask
      var lostColumns = 0
      for word in 0 ..< maskWordCount:
        lostMask[word] = columnMask[word] and (not verticalFree[bottom + 1][word]) and
          validMask[word]
        lostColumns += int(countSetBits(lostMask[word]))
        columnMask[word] = columnMask[word] and verticalFree[bottom + 1][word]
        if not stable:
          horizontal[word] = horizontalFree[top][word] and horizontalFree[bottom + 2][word]
      cleanColumns -= lostColumns
      if cleanColumns < 2:
        break
      if stable:
        for word in 0 ..< maskWordCount:
          var bits = lostMask[word]
          while bits != 0'u64:
            let column = word * 64 + int(countTrailingZeroBits(bits))
            let run = int(runId[column])
            runTotal -= int64(runLines[run]) - 1
            dec runLines[run]
            bits = bits and (bits - 1'u64)
  return total

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let landSize = nextInt(inputData, scanPos)
  var rows = newString(landSize * landSize)
  for row in 0 ..< landSize:
    readRow(inputData, scanPos, rows, row * landSize, landSize)
  appendOutput($solveCase(rows, landSize))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
