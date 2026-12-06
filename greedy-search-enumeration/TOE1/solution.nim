{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextChar(data: string, pos: var int): char =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r'):
    pos += 1
  if pos >= data.len:
    return '\0'
  result = data[pos]
  pos += 1

proc checkWin(grid: array[9, char], player: char): bool =
  let winLines = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
  for line in winLines:
    if grid[line[0]] == player and grid[line[1]] == player and grid[line[2]] == player:
      return true
  return false

var outputBuffer = ""
var caseCountStr = ""
while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
  caseCountStr.add inputData[scanPos]
  scanPos += 1

if caseCountStr.len == 0:
  stdout.write ""
  quit 0

var caseCount = 0
for i in 0 .. caseCountStr.len - 1:
  caseCount = caseCount * 10 + int(caseCountStr[i]) - 48

for caseIndex in 0 .. caseCount - 1:
  var grid: array[9, char]
  var xCount = 0
  var oCount = 0
  for row in 0 .. 2:
    for col in 0 .. 2:
      let ch = nextChar(inputData, scanPos)
      grid[row * 3 + col] = ch
      if ch == 'X':
        xCount += 1
      elif ch == 'O':
        oCount += 1

  let xWin = checkWin(grid, 'X')
  let oWin = checkWin(grid, 'O')

  var valid = true
  if xCount != oCount and xCount != oCount + 1:
    valid = false
  if xWin and oWin:
    valid = false
  if xWin and xCount != oCount + 1:
    valid = false
  if oWin and xCount != oCount:
    valid = false

  if valid:
    outputBuffer.add "yes"
  else:
    outputBuffer.add "no"
  outputBuffer.add '\n'

  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0