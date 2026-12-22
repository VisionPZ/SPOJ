{.push checks: off.}
{.passC: "-O3".}

const
  MaxKnights = 15
  Infinity = 1'i64 shl 60
  FlushChunk = 1 shl 18

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputData.len:
    return 0'i64
  var sign = 1'i64
  if inputData[scanPos] == '-':
    sign = -1'i64
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  sign * value

proc knightDistance(startX, startY, targetX, targetY: int64): int64 =
  var deltaX = if startX >= targetX: startX - targetX else: targetX - startX
  var deltaY = if startY >= targetY: startY - targetY else: targetY - startY
  if deltaX < deltaY:
    swap(deltaX, deltaY)
  if deltaX == 1'i64 and deltaY == 0'i64:
    return 3'i64
  if deltaX == 2'i64 and deltaY == 2'i64:
    return 4'i64
  var steps = (deltaX + 1'i64) shr 1
  let diagSteps = (deltaX + deltaY + 2'i64) div 3'i64
  if diagSteps > steps:
    steps = diagSteps
  if ((steps xor deltaX xor deltaY) and 1'i64) != 0'i64:
    inc steps
  steps

proc appendInt(target: var string, value: int64) =
  if value == 0'i64:
    target.add '0'
    return
  var digits: array[24, char]
  var remaining = value
  var digitCount = 0
  while remaining > 0'i64:
    digits[digitCount] = char(ord('0') + int(remaining mod 10'i64))
    remaining = remaining div 10'i64
    inc digitCount
  while digitCount > 0:
    dec digitCount
    target.add digits[digitCount]

var
  knightX: array[MaxKnights + 1, int64]
  knightY: array[MaxKnights + 1, int64]
  targetX: array[MaxKnights + 1, int64]
  targetY: array[MaxKnights + 1, int64]
  costMatrix: array[MaxKnights + 1, array[MaxKnights + 1, int64]]
  rowPotential: array[MaxKnights + 1, int64]
  colPotential: array[MaxKnights + 1, int64]
  matchedRow: array[MaxKnights + 1, int]
  prevCol: array[MaxKnights + 1, int]
  minSlack: array[MaxKnights + 1, int64]
  colUsed: array[MaxKnights + 1, bool]

var outputBuffer = ""
var caseNumber = 0'i64

while true:
  let knightCount = int(nextInt())
  if knightCount <= 0:
    break
  inc caseNumber
  for i in 1..knightCount:
    knightX[i] = nextInt()
    knightY[i] = nextInt()
  for j in 1..knightCount:
    targetX[j] = nextInt()
    targetY[j] = nextInt()
  for i in 1..knightCount:
    for j in 1..knightCount:
      costMatrix[i][j] = knightDistance(knightX[i], knightY[i], targetX[j], targetY[j])
  for j in 0..knightCount:
    rowPotential[j] = 0'i64
    colPotential[j] = 0'i64
    matchedRow[j] = 0
    prevCol[j] = 0
  for rowIdx in 1..knightCount:
    matchedRow[0] = rowIdx
    var curCol = 0
    for j in 0..knightCount:
      minSlack[j] = Infinity
      colUsed[j] = false
    while true:
      colUsed[curCol] = true
      let curRow = matchedRow[curCol]
      var delta = Infinity
      var nextCol = 0
      for j in 1..knightCount:
        if not colUsed[j]:
          let slack = costMatrix[curRow][j] - rowPotential[curRow] - colPotential[j]
          if slack < minSlack[j]:
            minSlack[j] = slack
            prevCol[j] = curCol
          if minSlack[j] < delta:
            delta = minSlack[j]
            nextCol = j
      for j in 0..knightCount:
        if colUsed[j]:
          rowPotential[matchedRow[j]] += delta
          colPotential[j] -= delta
        else:
          minSlack[j] -= delta
      curCol = nextCol
      if matchedRow[curCol] == 0:
        break
    while true:
      let parentCol = prevCol[curCol]
      matchedRow[curCol] = matchedRow[parentCol]
      curCol = parentCol
      if curCol == 0:
        break
  var totalMoves = 0'i64
  for j in 1..knightCount:
    totalMoves += costMatrix[matchedRow[j]][j]
  appendInt(outputBuffer, caseNumber)
  outputBuffer.add ". "
  appendInt(outputBuffer, totalMoves)
  outputBuffer.add '\n'
  if outputBuffer.len >= FlushChunk:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

if outputBuffer.len > 0:
  stdout.write outputBuffer
