{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const firstLetterWeight = 64
const rebuildThreshold = 512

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

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let tokenStart = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[tokenStart .. pos - 1]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let matrixSize = nextInt(inputData, scanPos)
  let queryCount = nextInt(inputData, scanPos)
  let stride = matrixSize + 1
  var grid = newSeq[int](matrixSize * matrixSize)
  var basePrefix = newSeq[int](stride * stride)
  var pendingAxis = newSeq[int](0)
  var pendingIndex = newSeq[int](0)
  var pendingPrefix = newSeq[int](0)
  var pendingCount = 0
  proc rebuildBase() =
    for row in 1 .. matrixSize:
      var rowSum = 0
      let rowBase = (row - 1) * matrixSize
      for column in 1 .. matrixSize:
        rowSum += grid[rowBase + column - 1]
        basePrefix[row * stride + column] = basePrefix[(row - 1) * stride + column] + rowSum
    pendingAxis.setLen 0
    pendingIndex.setLen 0
    pendingPrefix.setLen 0
    pendingCount = 0
  for row in 0 .. matrixSize - 1:
    let rowText = nextToken(inputData, scanPos)
    for column in 0 .. matrixSize - 1:
      grid[row * matrixSize + column] = int(rowText[column]) - firstLetterWeight
  rebuildBase()
  for queryIndex in 0 .. queryCount - 1:
    let operationKind = nextInt(inputData, scanPos)
    if operationKind == 0:
      let selector = nextInt(inputData, scanPos)
      let targetIndex = nextInt(inputData, scanPos)
      let replacement = nextToken(inputData, scanPos)
      let prefixOffset = pendingCount * stride
      var changed = false
      pendingPrefix.add 0
      if selector == 0:
        for column in 0 .. matrixSize - 1:
          let cellIndex = targetIndex * matrixSize + column
          let newWeight = int(replacement[column]) - firstLetterWeight
          let deltaValue = newWeight - grid[cellIndex]
          grid[cellIndex] = newWeight
          if deltaValue != 0:
            changed = true
          pendingPrefix.add pendingPrefix[prefixOffset + column] + deltaValue
      else:
        for row in 0 .. matrixSize - 1:
          let cellIndex = row * matrixSize + targetIndex
          let newWeight = int(replacement[row]) - firstLetterWeight
          let deltaValue = newWeight - grid[cellIndex]
          grid[cellIndex] = newWeight
          if deltaValue != 0:
            changed = true
          pendingPrefix.add pendingPrefix[prefixOffset + row] + deltaValue
      if changed:
        pendingAxis.add selector
        pendingIndex.add targetIndex
        pendingCount += 1
        if pendingCount >= rebuildThreshold:
          rebuildBase()
      else:
        pendingPrefix.setLen prefixOffset
    else:
      let topRow = nextInt(inputData, scanPos)
      let leftColumn = nextInt(inputData, scanPos)
      let bottomRow = nextInt(inputData, scanPos)
      let rightColumn = nextInt(inputData, scanPos)
      var regionTotal = basePrefix[(bottomRow + 1) * stride + rightColumn + 1] -
                        basePrefix[topRow * stride + rightColumn + 1] -
                        basePrefix[(bottomRow + 1) * stride + leftColumn] +
                        basePrefix[topRow * stride + leftColumn]
      for pending in 0 .. pendingCount - 1:
        let offset = pending * stride
        if pendingAxis[pending] == 0:
          let rowIndex = pendingIndex[pending]
          if rowIndex >= topRow and rowIndex <= bottomRow:
            regionTotal += pendingPrefix[offset + rightColumn + 1] -
                           pendingPrefix[offset + leftColumn]
        else:
          let columnIndex = pendingIndex[pending]
          if columnIndex >= leftColumn and columnIndex <= rightColumn:
            regionTotal += pendingPrefix[offset + bottomRow + 1] -
                           pendingPrefix[offset + topRow]
      appendOutput($regionTotal)
      outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
