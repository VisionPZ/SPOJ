{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const cellCap = 2500
const infinity = 1 shl 29
const firstDigitValue = 48
const flushBlockBytes = 1 shl 16

const rowOffset = [-1, -2, -2, -1, 1, 2, 2, 1, -1, 0, 1, 0]
const colOffset = [-2, -1, 1, 2, 2, 1, -1, -2, 0, 1, 0, -1]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and
      inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  sign * value

var cellType: array[cellCap, int]
var adjacency: array[cellCap, seq[int]]
var matchLeft: array[cellCap, int]
var matchRight: array[cellCap, int]
var level: array[cellCap, int]
var queue: array[cellCap, int]
var leftCells: seq[int]

proc bfs(leftCount: int): bool =
  var head = 0
  var tail = 0
  for index in 0..<leftCount:
    let cell = leftCells[index]
    if matchLeft[cell] == -1:
      level[cell] = 0
      queue[tail] = cell
      inc tail
    else:
      level[cell] = infinity
  var reachable = false
  while head < tail:
    let cell = queue[head]
    inc head
    for target in adjacency[cell]:
      let partner = matchRight[target]
      if partner == -1:
        reachable = true
      elif level[partner] == infinity:
        level[partner] = level[cell] + 1
        queue[tail] = partner
        inc tail
  reachable

proc dfs(cell: int): bool =
  for target in adjacency[cell]:
    let partner = matchRight[target]
    if partner == -1 or (level[partner] == level[cell] + 1 and dfs(partner)):
      matchLeft[cell] = target
      matchRight[target] = cell
      return true
  level[cell] = infinity
  false

var caseIndex = 0
var outputBuffer = ""

while true:
  let rows = nextInt()
  let cols = nextInt()
  if rows == 0 and cols == 0:
    break
  inc caseIndex
  let cellCount = rows * cols
  for cell in 0..<cellCount:
    cellType[cell] = nextInt()
  for cell in 0..<cellCount:
    adjacency[cell].setLen(0)
    matchLeft[cell] = -1
    matchRight[cell] = -1
  leftCells.setLen(0)
  for row in 0..<rows:
    for col in 0..<cols:
      let cell = row * cols + col
      let artefact = cellType[cell]
      if artefact == -1:
        continue
      let parity = (row + col) and 1
      if parity == 0:
        leftCells.add cell
      for bit in 0..11:
        if (artefact and (1 shl bit)) != 0:
          let targetRow = row + rowOffset[bit]
          let targetCol = col + colOffset[bit]
          if targetRow < 0 or targetCol < 0 or targetRow >= rows or targetCol >= cols:
            continue
          let target = targetRow * cols + targetCol
          if cellType[target] == -1:
            continue
          if parity == 0:
            adjacency[cell].add target
          else:
            adjacency[target].add cell
  var matching = 0
  let leftCount = leftCells.len
  while bfs(leftCount):
    for index in 0..<leftCount:
      let cell = leftCells[index]
      if matchLeft[cell] == -1 and dfs(cell):
        inc matching
  outputBuffer.add $caseIndex
  outputBuffer.add ". "
  outputBuffer.add $matching
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

stdout.write outputBuffer
outputBuffer.setLen(0)
