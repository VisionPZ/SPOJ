{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    inc pos
  value

var rowCount = 0'i64
var columnCount = 0'i64
var plantCount = 0
var plantRow: seq[int64] = @[]
var plantColumn: seq[int64] = @[]

proc sortValues(values: var seq[int64]) =
  for index in 1..<values.len:
    let current = values[index]
    var walk = index - 1
    while walk >= 0 and values[walk] > current:
      values[walk + 1] = values[walk]
      dec walk
    values[walk + 1] = current

proc mergedColumnIntervals(row: int64, radius: int64): seq[(int64, int64)] =
  var pieces: seq[(int64, int64)] = @[]
  for index in 0..<plantCount:
    let rowGap = abs(row - plantRow[index])
    if rowGap <= radius:
      var lowEdge = plantColumn[index] - radius
      if lowEdge < 1: lowEdge = 1
      var highEdge = plantColumn[index] + radius
      if highEdge > columnCount: highEdge = columnCount
      if lowEdge <= highEdge:
        pieces.add (lowEdge, highEdge)
  for index in 1..<pieces.len:
    let current = pieces[index]
    var walk = index - 1
    while walk >= 0 and pieces[walk][0] > current[0]:
      pieces[walk + 1] = pieces[walk]
      dec walk
    pieces[walk + 1] = current
  var merged: seq[(int64, int64)] = @[]
  for piece in pieces:
    if merged.len > 0 and piece[0] <= merged[^1][1] + 1:
      if piece[1] > merged[^1][1]:
        merged[^1] = (merged[^1][0], piece[1])
    else:
      merged.add piece
  merged

proc unionArea(radius: int64): int64 =
  var rowBounds: seq[int64] = @[1'i64, rowCount + 1]
  for index in 0..<plantCount:
    var lowEdge = plantRow[index] - radius
    if lowEdge < 1: lowEdge = 1
    var highEdge = plantRow[index] + radius
    if highEdge > rowCount: highEdge = rowCount
    if lowEdge <= highEdge:
      rowBounds.add lowEdge
      rowBounds.add (highEdge + 1)
  sortValues(rowBounds)
  var total = 0'i64
  for boundIndex in 0..<rowBounds.len - 1:
    let rowLow = rowBounds[boundIndex]
    let rowHigh = rowBounds[boundIndex + 1] - 1
    if rowLow <= rowHigh:
      let merged = mergedColumnIntervals(rowLow, radius)
      var width = 0'i64
      for interval in merged:
        width += interval[1] - interval[0] + 1
      total += (rowHigh - rowLow + 1) * width
  total

proc subtractIntervals(outer, inner: seq[(int64, int64)]): seq[(int64, int64)] =
  var result: seq[(int64, int64)] = @[]
  for piece in outer:
    var currentStart = piece[0]
    for blocked in inner:
      if blocked[1] < currentStart: continue
      if blocked[0] > piece[1]: break
      if blocked[0] > currentStart:
        result.add (currentStart, blocked[0] - 1)
      if blocked[1] + 1 > currentStart:
        currentStart = blocked[1] + 1
    if currentStart <= piece[1]:
      result.add (currentStart, piece[1])
  result

proc intervalWidth(intervals: seq[(int64, int64)]): int64 =
  var width = 0'i64
  for interval in intervals:
    width += interval[1] - interval[0] + 1
  width

proc columnAt(intervals: seq[(int64, int64)], position: int64): int64 =
  var remaining = position
  for interval in intervals:
    let length = interval[1] - interval[0] + 1
    if remaining <= length:
      return interval[0] + remaining - 1
    remaining -= length
  -1'i64

proc selectCell(distance: int64, offset: int64): (int64, int64) =
  var rowBounds: seq[int64] = @[1'i64, rowCount + 1]
  for index in 0..<plantCount:
    for radius in [distance, distance - 1]:
      var lowEdge = plantRow[index] - radius
      if lowEdge < 1: lowEdge = 1
      var highEdge = plantRow[index] + radius
      if highEdge > rowCount: highEdge = rowCount
      if lowEdge <= highEdge:
        rowBounds.add lowEdge
        rowBounds.add (highEdge + 1)
  sortValues(rowBounds)
  var remaining = offset
  for boundIndex in 0..<rowBounds.len - 1:
    let rowLow = rowBounds[boundIndex]
    let rowHigh = rowBounds[boundIndex + 1] - 1
    if rowLow <= rowHigh:
      let exact = subtractIntervals(mergedColumnIntervals(rowLow, distance),
                                    mergedColumnIntervals(rowLow, distance - 1))
      let width = intervalWidth(exact)
      if width > 0:
        let slabCells = width * (rowHigh - rowLow + 1)
        if remaining > slabCells:
          remaining -= slabCells
        else:
          let answerRow = rowLow + (remaining - 1) div width
          let answerColumn = columnAt(exact, (remaining - 1) mod width + 1)
          return (answerRow, answerColumn)
  (-1'i64, -1'i64)

var outputBuffer = ""

while true:
  let firstValue = nextInt(inputData, scanPos)
  let secondValue = nextInt(inputData, scanPos)
  let thirdValue = nextInt(inputData, scanPos)
  if firstValue == 0 and secondValue == 0 and thirdValue == 0:
    break
  rowCount = firstValue
  columnCount = secondValue
  plantCount = int(thirdValue)
  plantRow.setLen plantCount
  plantColumn.setLen plantCount
  for index in 0..<plantCount:
    plantRow[index] = nextInt(inputData, scanPos)
    plantColumn[index] = nextInt(inputData, scanPos)
  let queryCount = int(nextInt(inputData, scanPos))
  var searchHigh = rowCount
  if columnCount > searchHigh: searchHigh = columnCount
  for _ in 0..<queryCount:
    let rank = nextInt(inputData, scanPos)
    var searchLow = 1'i64
    var searchTop = searchHigh
    while searchLow < searchTop:
      let middle = (searchLow + searchTop) div 2
      if unionArea(middle) - int64(plantCount) >= rank:
        searchTop = middle
      else:
        searchLow = middle + 1
    let distance = searchLow
    let previousArea = unionArea(distance - 1)
    let offset = rank - (previousArea - int64(plantCount))
    let (answerRow, answerColumn) = selectCell(distance, offset)
    outputBuffer.add $answerRow
    outputBuffer.add ' '
    outputBuffer.add $answerColumn
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  outputBuffer.add '-'
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
