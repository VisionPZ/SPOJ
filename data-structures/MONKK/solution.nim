{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextCell(data: string, pos: var int): char =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = data[pos]
  pos += 1

proc buildTable(data: string, pos: var int, rowCount, columnCount: int): seq[int32] =
  let stride = columnCount + 1
  var cumulative = newSeq[int32]((rowCount + 1) * stride)
  for rowIndex in 0 ..< rowCount:
    var rowTotal = 0'i32
    let currentBase = (rowIndex + 1) * stride
    let previousBase = rowIndex * stride
    for columnIndex in 0 ..< columnCount:
      let cellChar = nextCell(data, pos)
      var cellValue = 0'i32
      if cellChar == 'B':
        cellValue = 1
      elif cellChar == 'T':
        cellValue = -1
      rowTotal += cellValue
      cumulative[currentBase + columnIndex + 1] = cumulative[previousBase + columnIndex + 1] + rowTotal
  return cumulative

proc bestSquare(rowCount, columnCount: int, cumulative: seq[int32]): int32 =
  let stride = columnCount + 1
  let table = cast[ptr UncheckedArray[int32]](unsafeAddr cumulative[0])
  var best = 0'i32
  var sideLength = min(rowCount, columnCount)
  while sideLength >= 1:
    if sideLength * sideLength <= int(best):
      break
    let windowEnd = columnCount - sideLength
    var topRow = 0
    while topRow + sideLength <= rowCount:
      let upperBase = topRow * stride
      let lowerBase = (topRow + sideLength) * stride
      var bestRow = 0'i32
      var leftColumn = 0
      while leftColumn <= windowEnd:
        let squareTotal = table[lowerBase + leftColumn + sideLength] - table[upperBase + leftColumn + sideLength] - table[lowerBase + leftColumn] + table[upperBase + leftColumn]
        if squareTotal > bestRow:
          bestRow = squareTotal
        leftColumn += 1
      if bestRow > best:
        best = bestRow
      topRow += 1
    sideLength -= 1
  return best

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  let cumulative = buildTable(inputData, scanPos, rowCount, columnCount)
  let bestTotal = bestSquare(rowCount, columnCount, cumulative)
  appendOutput("Case " & $caseIndex & ": " & $bestTotal & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
