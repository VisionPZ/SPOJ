{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  cellCount = 12
  lineCount = 6
  targetLineSum = 26
  firstLetterCode = 65
  lastLetterCode = 76
  blankCharCode = 120
  lineWidth = 9

  firstCellLine: array[cellCount, int] = [2, 0, 0, 0, 0, 2, 3, 1, 1, 1, 1, 4]
  secondCellLine: array[cellCount, int] = [3, 4, 2, 3, 5, 4, 5, 2, 4, 5, 3, 5]
  minMissingSum: array[4, int] = [0, 1, 3, 6]
  maxMissingSum: array[4, int] = [0, 12, 23, 33]

  templateRows: array[5, string] = [
    "....#....",
    ".#.#.#.#.",
    "..#...#..",
    ".#.#.#.#.",
    "....#...."
  ]

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)

proc parseStarCells(inputData: string, cellValues: var array[cellCount, int]) =
  var scanPos = 0
  var filledIndex = 0
  let totalLen = inputData.len
  while scanPos < totalLen and filledIndex < cellCount:
    let charCode = ord(inputData[scanPos])
    if charCode == blankCharCode:
      cellValues[filledIndex] = 0
      inc filledIndex
    elif charCode >= firstLetterCode and charCode <= lastLetterCode:
      cellValues[filledIndex] = charCode - firstLetterCode + 1
      inc filledIndex
    inc scanPos

proc canCompleteLine(lineIndex: int, lineSums, lineCounts: array[lineCount, int],
                     valueUsed: array[cellCount + 1, bool]): bool =
  let missingCount = 4 - lineCounts[lineIndex]
  let remainingSum = targetLineSum - lineSums[lineIndex]
  if remainingSum < minMissingSum[missingCount] or remainingSum > maxMissingSum[missingCount]:
    return false
  if missingCount == 1:
    return not valueUsed[remainingSum]
  result = true

proc searchStar(cellIndex: int, cellValues: var array[cellCount, int],
                lineSums, lineCounts: var array[lineCount, int],
                valueUsed: var array[cellCount + 1, bool]): bool =
  if cellIndex == cellCount:
    return true
  if cellValues[cellIndex] != 0:
    return searchStar(cellIndex + 1, cellValues, lineSums, lineCounts, valueUsed)
  let firstLine = firstCellLine[cellIndex]
  let secondLine = secondCellLine[cellIndex]
  for candidate in 1 .. cellCount:
    if valueUsed[candidate]:
      continue
    valueUsed[candidate] = true
    cellValues[cellIndex] = candidate
    lineSums[firstLine] = lineSums[firstLine] + candidate
    lineCounts[firstLine] = lineCounts[firstLine] + 1
    lineSums[secondLine] = lineSums[secondLine] + candidate
    lineCounts[secondLine] = lineCounts[secondLine] + 1
    if canCompleteLine(firstLine, lineSums, lineCounts, valueUsed) and
       canCompleteLine(secondLine, lineSums, lineCounts, valueUsed):
      if searchStar(cellIndex + 1, cellValues, lineSums, lineCounts, valueUsed):
        return true
    lineSums[firstLine] = lineSums[firstLine] - candidate
    lineCounts[firstLine] = lineCounts[firstLine] - 1
    lineSums[secondLine] = lineSums[secondLine] - candidate
    lineCounts[secondLine] = lineCounts[secondLine] - 1
    cellValues[cellIndex] = 0
    valueUsed[candidate] = false
  result = false

proc renderStar(cellValues: array[cellCount, int], outputBuffer: var string) =
  var rendered = newString(5 * (lineWidth + 1))
  var writePos = 0
  var cellIndex = 0
  for rowIndex in 0 .. 4:
    let pattern = templateRows[rowIndex]
    for colIndex in 0 ..< lineWidth:
      let symbol = pattern[colIndex]
      if symbol == '#':
        rendered[writePos] = chr(firstLetterCode + cellValues[cellIndex] - 1)
        inc cellIndex
      else:
        rendered[writePos] = symbol
      inc writePos
    rendered[writePos] = '\n'
    inc writePos
  appendOutput(outputBuffer, rendered)

proc solveMain() =
  let inputData = readAllInput()
  var cellValues: array[cellCount, int]
  parseStarCells(inputData, cellValues)
  var lineSums: array[lineCount, int]
  var lineCounts: array[lineCount, int]
  var valueUsed: array[cellCount + 1, bool]
  for cellIndex in 0 ..< cellCount:
    let fixedValue = cellValues[cellIndex]
    if fixedValue != 0:
      valueUsed[fixedValue] = true
      let firstLine = firstCellLine[cellIndex]
      let secondLine = secondCellLine[cellIndex]
      lineSums[firstLine] = lineSums[firstLine] + fixedValue
      lineCounts[firstLine] = lineCounts[firstLine] + 1
      lineSums[secondLine] = lineSums[secondLine] + fixedValue
      lineCounts[secondLine] = lineCounts[secondLine] + 1
  discard searchStar(0, cellValues, lineSums, lineCounts, valueUsed)
  var outputBuffer = newString(0)
  renderStar(cellValues, outputBuffer)
  flushOutput(outputBuffer)

solveMain()
