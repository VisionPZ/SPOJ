{.push checks: off.}
{.passC: "-O3".}

const gridSize = 120
const flushBlockBytes = 1 shl 18

var tilePresent: array[gridSize, array[gridSize, bool]]
var matchedColumn: array[gridSize, int]

proc augment(row: int, visited: var array[gridSize, bool]): bool =
  for column in 0 .. gridSize - 1:
    if tilePresent[row][column] and not visited[column]:
      visited[column] = true
      if matchedColumn[column] == -1 or augment(matchedColumn[column], visited):
        matchedColumn[column] = row
        return true
  return false

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value

var outputBuffer = ""
let roomCount = nextInt(inputData, scanPos)
for roomIndex in 1 .. roomCount:
  for row in 0 .. gridSize - 1:
    for column in 0 .. gridSize - 1:
      tilePresent[row][column] = false
  for column in 0 .. gridSize - 1:
    matchedColumn[column] = -1
  let missingCount = nextInt(inputData, scanPos)
  for missingIndex in 1 .. missingCount:
    let row = nextInt(inputData, scanPos)
    let column = nextInt(inputData, scanPos)
    tilePresent[row][column] = true
  var matchingCount = 0
  for row in 0 .. gridSize - 1:
    var visited: array[gridSize, bool]
    if augment(row, visited):
      matchingCount = matchingCount + 1
  outputBuffer.add $matchingCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
