{.push checks: off.}
{.passC: "-O3".}

const
  maxMatrixSize = 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  infinityCost = 1_000_000_000_000_000_000'i64

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  result = parsedValue

proc solveAssignment(
  size: int,
  profitMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
): int64 =
  var maxCellProfit: int64 = 0
  for row in 1..size:
    for col in 1..size:
      if profitMatrix[row][col] > maxCellProfit:
        maxCellProfit = profitMatrix[row][col]
  var rowPotential: array[maxMatrixSize, int64]
  var colPotential: array[maxMatrixSize, int64]
  var colMatch: array[maxMatrixSize, int]
  var prevCol: array[maxMatrixSize, int]
  for startRow in 1..size:
    colMatch[0] = startRow
    var curCol = 0
    var minSlack: array[maxMatrixSize, int64]
    var colUsed: array[maxMatrixSize, bool]
    for col in 0..size:
      minSlack[col] = infinityCost
      colUsed[col] = false
    while true:
      colUsed[curCol] = true
      let curRow = colMatch[curCol]
      var bestDelta: int64 = infinityCost
      var nextCol = 0
      for col in 1..size:
        if not colUsed[col]:
          let cellCost = maxCellProfit - profitMatrix[curRow][col]
          let reducedCost = cellCost - rowPotential[curRow] - colPotential[col]
          if reducedCost < minSlack[col]:
            minSlack[col] = reducedCost
            prevCol[col] = curCol
          if minSlack[col] < bestDelta:
            bestDelta = minSlack[col]
            nextCol = col
      for col in 0..size:
        if colUsed[col]:
          rowPotential[colMatch[col]] += bestDelta
          colPotential[col] -= bestDelta
        else:
          minSlack[col] -= bestDelta
      curCol = nextCol
      if colMatch[curCol] == 0:
        break
    while true:
      let linkCol = prevCol[curCol]
      colMatch[curCol] = colMatch[linkCol]
      curCol = linkCol
      if curCol == 0:
        break
  var totalProfit: int64 = 0
  for col in 1..size:
    totalProfit += profitMatrix[colMatch[col]][col]
  result = totalProfit

proc main() =
  var inputData = newStringOfCap(flushBlockBytes)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add(' ')
  var scanPos = 0
  let testCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var waiterMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  var customerMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  var profitMatrix: array[maxMatrixSize, array[maxMatrixSize, int64]]
  for caseIndex in 1..testCount:
    let size = int(nextInt64(inputData, scanPos))
    for row in 1..size:
      for col in 1..size:
        waiterMatrix[row][col] = nextInt64(inputData, scanPos)
    for row in 1..size:
      for col in 1..size:
        customerMatrix[row][col] = nextInt64(inputData, scanPos)
    for row in 1..size:
      for col in 1..size:
        let price = nextInt64(inputData, scanPos)
        let waiters = waiterMatrix[row][col]
        let customers = customerMatrix[row][col]
        let served = if waiters < customers: waiters else: customers
        profitMatrix[row][col] = served * price
    let answer = solveAssignment(size, profitMatrix)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
