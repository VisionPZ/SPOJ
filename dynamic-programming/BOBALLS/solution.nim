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

proc nextField(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1
  var field = ""
  while pos < data.len and data[pos] != ' ' and data[pos] != '\n' and data[pos] != '\r' and data[pos] != '\t':
    field.add data[pos]
    pos += 1
  return field

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  var grid = newSeq[string](rowCount)
  for rowIndex in 0 .. rowCount - 1:
    grid[rowIndex] = nextField(inputData, scanPos)
  let cellCount = rowCount * columnCount
  var cellValues = newSeq[int](cellCount)
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 0 .. columnCount - 1:
      let cellChar = grid[rowIndex][columnIndex]
      if cellChar != 'P':
        cellValues[rowIndex * columnCount + columnIndex] = int(cellChar) - 48
  var currentProb = newSeq[float](columnCount * columnCount)
  var nextProb = newSeq[float](columnCount * columnCount)
  var visits = newSeq[float](columnCount * columnCount)
  var singleExpected = newSeq[float](columnCount)
  var overlap = newSeq[float](columnCount * columnCount)
  var runSum = newSeq[float](columnCount)
  for startColumn in 0 .. columnCount - 1:
    currentProb[startColumn * columnCount + startColumn] = 1.0
  for rowIndex in 0 .. rowCount - 1:
    for indexValue in 0 .. columnCount * columnCount - 1:
      nextProb[indexValue] = 0.0
      visits[indexValue] = 0.0
    let rowBase = rowIndex * columnCount
    for columnIndex in 0 .. columnCount - 1:
      let offset = columnIndex * columnCount
      if rowIndex < rowCount - 1 and grid[rowIndex + 1][columnIndex] == 'P':
        continue
      for startColumn in 0 .. columnCount - 1:
        let probability = currentProb[offset + startColumn]
        if probability != 0.0:
          visits[offset + startColumn] = probability
          if rowIndex < rowCount - 1:
            nextProb[offset + startColumn] = nextProb[offset + startColumn] + probability
    if rowIndex < rowCount - 1:
      let platformRow = grid[rowIndex + 1]
      var columnIndex = 1
      while columnIndex < columnCount - 1:
        if platformRow[columnIndex] != 'P':
          columnIndex += 1
          continue
        let runStart = columnIndex
        while columnIndex < columnCount - 1 and platformRow[columnIndex] == 'P':
          columnIndex += 1
        let runEnd = columnIndex - 1
        let leftExit = runStart - 1
        let rightExit = runEnd + 1
        for startColumn in 0 .. columnCount - 1:
          runSum[startColumn] = 0.0
        for runColumn in runStart .. runEnd:
          let offset = runColumn * columnCount
          for startColumn in 0 .. columnCount - 1:
            runSum[startColumn] = runSum[startColumn] + currentProb[offset + startColumn]
        let half = 0.5
        for runColumn in runStart .. runEnd:
          let offset = runColumn * columnCount
          for startColumn in 0 .. columnCount - 1:
            let probability = currentProb[offset + startColumn]
            if probability != 0.0 or runSum[startColumn] != 0.0:
              visits[offset + startColumn] = visits[offset + startColumn] + half * (probability + runSum[startColumn])
        for startColumn in 0 .. columnCount - 1:
          let halfSum = half * runSum[startColumn]
          if halfSum != 0.0:
            visits[leftExit * columnCount + startColumn] = visits[leftExit * columnCount + startColumn] + halfSum
            visits[rightExit * columnCount + startColumn] = visits[rightExit * columnCount + startColumn] + halfSum
            nextProb[leftExit * columnCount + startColumn] = nextProb[leftExit * columnCount + startColumn] + halfSum
            nextProb[rightExit * columnCount + startColumn] = nextProb[rightExit * columnCount + startColumn] + halfSum
    for cellIndex in 0 .. columnCount - 1:
      let cellValue = float(cellValues[rowBase + cellIndex])
      if cellValue == 0.0:
        continue
      let offset = cellIndex * columnCount
      var lowActive = 0
      while lowActive < columnCount and visits[offset + lowActive] == 0.0:
        lowActive += 1
      if lowActive == columnCount:
        continue
      var highActive = columnCount - 1
      while visits[offset + highActive] == 0.0:
        highActive -= 1
      var firstColumn = lowActive
      while firstColumn + 1 <= highActive:
        let firstWeight = visits[offset + firstColumn]
        let secondWeight = visits[offset + firstColumn + 1]
        if firstWeight != 0.0:
          singleExpected[firstColumn] = singleExpected[firstColumn] + cellValue * firstWeight
        if secondWeight != 0.0:
          singleExpected[firstColumn + 1] = singleExpected[firstColumn + 1] + cellValue * secondWeight
        let scaledFirst = firstWeight * cellValue
        let scaledSecond = secondWeight * cellValue
        let firstBase = firstColumn * columnCount
        let secondBase = firstBase + columnCount
        let diagonalSlot = firstBase + firstColumn
        overlap[diagonalSlot] = overlap[diagonalSlot] + scaledFirst * firstWeight
        for secondColumn in firstColumn + 1 .. highActive:
          let sourceValue = visits[offset + secondColumn]
          let firstSlot = firstBase + secondColumn
          overlap[firstSlot] = overlap[firstSlot] + scaledFirst * sourceValue
          let secondSlot = secondBase + secondColumn
          overlap[secondSlot] = overlap[secondSlot] + scaledSecond * sourceValue
        firstColumn += 2
      if firstColumn <= highActive:
        let firstWeight = visits[offset + firstColumn]
        if firstWeight != 0.0:
          singleExpected[firstColumn] = singleExpected[firstColumn] + cellValue * firstWeight
          let scaledWeight = firstWeight * cellValue
          let overlapBase = firstColumn * columnCount
          for secondColumn in firstColumn .. highActive:
            let targetSlot = overlapBase + secondColumn
            overlap[targetSlot] = overlap[targetSlot] + scaledWeight * visits[offset + secondColumn]
    swap(currentProb, nextProb)

  var bestExpected = 0.0
  for firstColumn in 0 .. columnCount - 1:
    for secondColumn in firstColumn .. columnCount - 1:
      let candidate = singleExpected[firstColumn] + singleExpected[secondColumn] - overlap[firstColumn * columnCount + secondColumn]
      if candidate > bestExpected:
        bestExpected = candidate
  let scaledScore = int(bestExpected * 10000.0 + 0.5)
  let wholePart = scaledScore div 10000
  let fractionPart = scaledScore mod 10000
  var fractionText = $(fractionPart)
  while fractionText.len < 4:
    fractionText = "0" & fractionText
  appendOutput($(wholePart) & "." & fractionText)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
