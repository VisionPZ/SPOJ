{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const rowBitsPerWord = 64

type
  Column = tuple[lowWord, highWord: uint64]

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

proc nextColor(data: string, pos: var int): char =
  while pos < data.len and data[pos] != 'B' and data[pos] != 'R':
    pos += 1
  let foundColor = data[pos]
  pos += 1
  return foundColor

proc setBit(column: var Column, rowIndex: int) =
  if rowIndex < rowBitsPerWord:
    column.lowWord = column.lowWord or (1'u64 shl rowIndex)
  else:
    column.highWord = column.highWord or (1'u64 shl (rowIndex - rowBitsPerWord))

proc xorColumn(left, right: Column): Column =
  (lowWord: left.lowWord xor right.lowWord,
   highWord: left.highWord xor right.highWord)

proc compareColumns(left, right: Column): int =
  if left.highWord < right.highWord:
    return -1
  if left.highWord > right.highWord:
    return 1
  if left.lowWord < right.lowWord:
    return -1
  if left.lowWord > right.lowWord:
    return 1
  return 0

proc readGrid(data: string, pos: var int, rowCount, columnCount: int): seq[Column] =
  result = newSeq[Column](columnCount)
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 0 .. columnCount - 1:
      if nextColor(data, pos) == 'B':
        setBit(result[columnIndex], rowIndex)

proc normalizedKeys(columns: seq[Column], baseIndex: int): seq[Column] =
  result = newSeq[Column](columns.len)
  let baseColumn = columns[baseIndex]
  for columnIndex in 0 .. columns.len - 1:
    result[columnIndex] = xorColumn(columns[columnIndex], baseColumn)
  sort(result, compareColumns)

proc transformable(initial, final: seq[Column]): bool =
  let initialKeys = normalizedKeys(initial, 0)
  for baseIndex in 0 .. final.len - 1:
    let finalKeys = normalizedKeys(final, baseIndex)
    var sameKeys = true
    for keyIndex in 0 .. initialKeys.len - 1:
      if initialKeys[keyIndex] != finalKeys[keyIndex]:
        sameKeys = false
        break
    if sameKeys:
      return true
  return false

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let blockCount = nextInt(inputData, scanPos)
for blockIndex in 0 .. blockCount - 1:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  let initialColumns = readGrid(inputData, scanPos, rowCount, columnCount)
  let finalColumns = readGrid(inputData, scanPos, rowCount, columnCount)
  if transformable(initialColumns, finalColumns):
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")
stdout.write outputBuffer
outputBuffer.setLen 0
