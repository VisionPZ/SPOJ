{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const negativeInfinity = low(int)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    inc pos
  value

let boardSize = nextInt(inputData, scanPos)
var board = newSeq[int](boardSize * boardSize)
var rowSum = newSeq[int](boardSize)
var colSum = newSeq[int](boardSize)
for row in 0 ..< boardSize:
  for col in 0 ..< boardSize:
    let cellValue = nextInt(inputData, scanPos)
    board[row * boardSize + col] = cellValue
    rowSum[row] += cellValue
    colSum[col] += cellValue

var best = -1

for row in 0 ..< boardSize:
  var bestWeight = negativeInfinity
  var secondWeight = negativeInfinity
  let rowOffset = row * boardSize
  for col in 0 ..< boardSize:
    let weight = colSum[col] - 2 * board[rowOffset + col]
    if weight > bestWeight:
      secondWeight = bestWeight
      bestWeight = weight
    elif weight > secondWeight:
      secondWeight = weight
  let candidate = rowSum[row] + bestWeight + secondWeight
  if candidate > best:
    best = candidate

for col in 0 ..< boardSize:
  var bestWeight = negativeInfinity
  var secondWeight = negativeInfinity
  for row in 0 ..< boardSize:
    let weight = rowSum[row] - 2 * board[row * boardSize + col]
    if weight > bestWeight:
      secondWeight = bestWeight
      bestWeight = weight
    elif weight > secondWeight:
      secondWeight = weight
  let candidate = colSum[col] + bestWeight + secondWeight
  if candidate > best:
    best = candidate

for rowFirst in 0 ..< boardSize - 1:
  let firstOffset = rowFirst * boardSize
  for rowSecond in rowFirst + 1 ..< boardSize:
    let secondOffset = rowSecond * boardSize
    var pBest = negativeInfinity
    var pIndex = -1
    var pSecond = negativeInfinity
    var qBest = negativeInfinity
    var qIndex = -1
    var qSecond = negativeInfinity
    for col in 0 ..< boardSize:
      let columnSum = colSum[col]
      let firstValue = board[firstOffset + col]
      let secondValue = board[secondOffset + col]
      let pValue = columnSum - 2 * firstValue - secondValue
      let qValue = columnSum - 2 * secondValue - firstValue
      if pValue > pBest:
        pSecond = pBest
        pBest = pValue
        pIndex = col
      elif pValue > pSecond:
        pSecond = pValue
      if qValue > qBest:
        qSecond = qBest
        qBest = qValue
        qIndex = col
      elif qValue > qSecond:
        qSecond = qValue
    var paired: int
    if pIndex != qIndex:
      paired = pBest + qBest
    else:
      paired = max(pBest + qSecond, pSecond + qBest)
    let candidate = rowSum[rowFirst] + rowSum[rowSecond] + paired
    if candidate > best:
      best = candidate

var outputBuffer = ""
outputBuffer.add $best
outputBuffer.add '\n'
stdout.write outputBuffer
