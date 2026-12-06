{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const coordinateLimit = 2
const coordinateValues = 3
const boardCellCount = 19
const pieceCount = 27
const rowCount = 5
const directionCount = 3
const rowLengths = [3, 4, 5, 4, 3]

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc decodeLabel(code: int): array[rowCount, int] =
  var remaining = code
  for position in countdown(rowCount - 1, 0):
    result[position] = remaining mod coordinateValues
    remaining = remaining div coordinateValues

type BoardCell = tuple[xIndex: int, yIndex: int, zIndex: int]

var boardCells = newSeq[BoardCell](0)
for xCoordinate in -coordinateLimit .. coordinateLimit:
  for yCoordinate in -coordinateLimit .. coordinateLimit:
    let zCoordinate = -xCoordinate - yCoordinate
    if zCoordinate >= -coordinateLimit and zCoordinate <= coordinateLimit:
      boardCells.add((xCoordinate + coordinateLimit, yCoordinate + coordinateLimit,
                      zCoordinate + coordinateLimit))

var firstPairs = newSeq[tuple[firstLabels: array[rowCount, int],
                              secondLabels: array[rowCount, int]]](0)
for firstCode in 0 ..< 243:
  let firstLabels = decodeLabel(firstCode)
  for secondCode in 0 ..< 243:
    let secondLabels = decodeLabel(secondCode)
    var usedPieces = repeat(false, 45)
    var validPair = true
    for cell in boardCells:
      let pieceNumber = (firstLabels[cell.xIndex] * 3 + secondLabels[cell.yIndex]) * 5 + cell.zIndex
      if usedPieces[pieceNumber]:
        validPair = false
        break
      usedPieces[pieceNumber] = true
    if validPair:
      firstPairs.add((firstLabels, secondLabels))

var labelConfigs = newSeq[array[directionCount * rowCount, int]](0)
for firstPair in firstPairs:
  for thirdCode in 0 ..< 243:
    let thirdLabels = decodeLabel(thirdCode)
    var usedPieces = repeat(false, pieceCount)
    var validTriple = true
    for cell in boardCells:
      let pieceNumber = firstPair.firstLabels[cell.xIndex] * 9 +
                        firstPair.secondLabels[cell.yIndex] * 3 + thirdLabels[cell.zIndex]
      if usedPieces[pieceNumber]:
        validTriple = false
        break
      usedPieces[pieceNumber] = true
    if validTriple:
      var config: array[directionCount * rowCount, int]
      for rowIndex in 0 ..< rowCount:
        config[rowIndex] = firstPair.firstLabels[rowIndex]
        config[rowCount + rowIndex] = firstPair.secondLabels[rowIndex]
        config[2 * rowCount + rowIndex] = thirdLabels[rowIndex]
      labelConfigs.add config

let testCount = nextInt(inputData, scanPos)
for caseNumber in 1 .. testCount:
  var directionValues: array[directionCount, array[coordinateValues, int]]
  for directionIndex in 0 ..< directionCount:
    for valueIndex in 0 ..< coordinateValues:
      directionValues[directionIndex][valueIndex] = nextInt(inputData, scanPos)
  var bestScore = 0
  for config in labelConfigs:
    var totalScore = 0
    for directionIndex in 0 ..< directionCount:
      for rowIndex in 0 ..< rowCount:
        let valueIndex = config[directionIndex * rowCount + rowIndex]
        totalScore += rowLengths[rowIndex] * directionValues[directionIndex][valueIndex]
    if totalScore > bestScore:
      bestScore = totalScore
  appendOutput("Test #" & $caseNumber & "\n")
  appendOutput($bestScore & "\n\n")

stdout.write outputBuffer
outputBuffer.setLen 0
