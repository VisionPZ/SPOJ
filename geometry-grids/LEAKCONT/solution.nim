{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  maxContainers = 20
  maxHalfSide = 10
  maxMaskSize = 1 shl maxHalfSide
  infinityCost = 1000000

var popCountTable: array[maxMaskSize, int]
for maskValue in 1 ..< maxMaskSize:
  popCountTable[maskValue] = popCountTable[maskValue shr 1] + (maskValue and 1)

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  return parsedValue

proc readAllInput(): string =
  var inputBuffer = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputBuffer.add lineBuffer
    inputBuffer.add '\n'
  return inputBuffer

proc solveCase(gridRows, gridCols, existingCount, newCount: int,
               rowCoords, colCoords: array[maxContainers, int]): int =
  var rowToId: array[101, int]
  var colToId: array[101, int]
  for i in 0 .. 100:
    rowToId[i] = -1
    colToId[i] = -1

  var usedRows = 0
  var usedCols = 0
  var edgeRow: array[maxContainers, int]
  var edgeCol: array[maxContainers, int]

  for i in 0 ..< existingCount:
    let rawRow = rowCoords[i]
    let rawCol = colCoords[i]
    if rowToId[rawRow] < 0:
      rowToId[rawRow] = usedRows
      inc usedRows
    if colToId[rawCol] < 0:
      colToId[rawCol] = usedCols
      inc usedCols
    edgeRow[i] = rowToId[rawRow]
    edgeCol[i] = colToId[rawCol]

  var rowAdj: array[maxContainers, array[maxContainers, int]]
  var rowDeg: array[maxContainers, int]
  var colAdj: array[maxContainers, array[maxContainers, int]]
  var colDeg: array[maxContainers, int]

  for i in 0 ..< existingCount:
    let rowId = edgeRow[i]
    let colId = edgeCol[i]
    rowAdj[rowId][rowDeg[rowId]] = colId
    inc rowDeg[rowId]
    colAdj[colId][colDeg[colId]] = rowId
    inc colDeg[colId]

  var visitedRow: array[maxContainers, bool]
  var visitedCol: array[maxContainers, bool]
  var minUncovered: array[maxContainers + 1, array[maxContainers + 1, int]]
  var nextUncovered: array[maxContainers + 1, array[maxContainers + 1, int]]

  for rowIdx in 0 .. usedRows:
    for colIdx in 0 .. usedCols:
      minUncovered[rowIdx][colIdx] = infinityCost
  minUncovered[0][0] = 0

  var curMaxRows = 0
  var curMaxCols = 0

  for startRow in 0 ..< usedRows:
    if visitedRow[startRow]:
      continue
    var compRows: array[maxContainers, int]
    var compCols: array[maxContainers, int]
    var compRowCount = 0
    var compColCount = 0
    var stackSide: array[maxContainers * 2, int]
    var stackNode: array[maxContainers * 2, int]
    var stackTop = 0
    stackSide[stackTop] = 0
    stackNode[stackTop] = startRow
    inc stackTop
    visitedRow[startRow] = true
    var compEdgeCount = 0

    while stackTop > 0:
      dec stackTop
      let side = stackSide[stackTop]
      let node = stackNode[stackTop]
      if side == 0:
        compRows[compRowCount] = node
        inc compRowCount
        for i in 0 ..< rowDeg[node]:
          let neighbor = rowAdj[node][i]
          inc compEdgeCount
          if not visitedCol[neighbor]:
            visitedCol[neighbor] = true
            stackSide[stackTop] = 1
            stackNode[stackTop] = neighbor
            inc stackTop
      else:
        compCols[compColCount] = node
        inc compColCount
        for i in 0 ..< colDeg[node]:
          let neighbor = colAdj[node][i]
          if not visitedRow[neighbor]:
            visitedRow[neighbor] = true
            stackSide[stackTop] = 0
            stackNode[stackTop] = neighbor
            inc stackTop

    let isTree = (compEdgeCount == compRowCount + compColCount - 1)
    var localRowIdx: array[maxContainers, int]
    var localColIdx: array[maxContainers, int]
    for i in 0 ..< compRowCount:
      localRowIdx[compRows[i]] = i
    for i in 0 ..< compColCount:
      localColIdx[compCols[i]] = i

    var smallSide = compRowCount
    var largeSide = compColCount
    var swappedSides = false
    if compRowCount > compColCount:
      swappedSides = true
      smallSide = compColCount
      largeSide = compRowCount

    var largeMask: array[maxContainers, int]
    for i in 0 ..< largeSide:
      largeMask[i] = 0

    for i in 0 ..< compRowCount:
      let rowNode = compRows[i]
      for j in 0 ..< rowDeg[rowNode]:
        let colNode = rowAdj[rowNode][j]
        let mappedRow = localRowIdx[rowNode]
        let mappedCol = localColIdx[colNode]
        if swappedSides:
          largeMask[mappedRow] = largeMask[mappedRow] or (1 shl mappedCol)
        else:
          largeMask[mappedCol] = largeMask[mappedCol] or (1 shl mappedRow)

    var minLargeForSmall: array[maxHalfSide + 1, int]
    for i in 0 .. smallSide:
      minLargeForSmall[i] = infinityCost

    let subsetLimit = 1 shl smallSide
    for chosenMask in 0 ..< subsetLimit:
      let chosenSmall = popCountTable[chosenMask]
      var forcedLarge = 0
      for i in 0 ..< largeSide:
        if (largeMask[i] and (not chosenMask)) != 0:
          inc forcedLarge
      if forcedLarge < minLargeForSmall[chosenSmall]:
        minLargeForSmall[chosenSmall] = forcedLarge

    var optAddRows: array[256, int]
    var optAddCols: array[256, int]
    var optAddTrees: array[256, int]
    var optCount = 0

    for smallCount in 0 .. smallSide:
      let lowLarge = minLargeForSmall[smallCount]
      if lowLarge > largeSide:
        continue
      for largeCount in lowLarge .. largeSide:
        let addTree = if isTree and smallCount == smallSide and largeCount == largeSide: 1 else: 0
        if swappedSides:
          optAddRows[optCount] = largeCount
          optAddCols[optCount] = smallCount
        else:
          optAddRows[optCount] = smallCount
          optAddCols[optCount] = largeCount
        optAddTrees[optCount] = addTree
        inc optCount

    let nextMaxRows = curMaxRows + compRowCount
    let nextMaxCols = curMaxCols + compColCount
    for rowIdx in 0 .. nextMaxRows:
      for colIdx in 0 .. nextMaxCols:
        nextUncovered[rowIdx][colIdx] = infinityCost

    for rowIdx in 0 .. curMaxRows:
      for colIdx in 0 .. curMaxCols:
        let curValue = minUncovered[rowIdx][colIdx]
        if curValue >= infinityCost:
          continue
        for i in 0 ..< optCount:
          let targetRow = rowIdx + optAddRows[i]
          let targetCol = colIdx + optAddCols[i]
          let candidate = curValue + optAddTrees[i]
          if candidate < nextUncovered[targetRow][targetCol]:
            nextUncovered[targetRow][targetCol] = candidate

    for rowIdx in 0 .. nextMaxRows:
      for colIdx in 0 .. nextMaxCols:
        minUncovered[rowIdx][colIdx] = nextUncovered[rowIdx][colIdx]
    curMaxRows = nextMaxRows
    curMaxCols = nextMaxCols

  let emptyRows = gridRows - usedRows
  let emptyCols = gridCols - usedCols
  let totalContainers = existingCount + newCount
  var bestCorroded = gridRows * gridCols + 1
  if emptyRows <= newCount or emptyCols <= newCount:
    bestCorroded = gridRows * gridCols

  for rowIdx in 0 .. usedRows:
    for colIdx in 0 .. usedCols:
      let baseUncovered = minUncovered[rowIdx][colIdx]
      if baseUncovered > newCount:
        continue
      let spareNew = newCount - baseUncovered
      let maxExtraRows = if emptyRows < spareNew: emptyRows else: spareNew
      for extraRows in 0 .. maxExtraRows:
        let totalRows = rowIdx + extraRows
        if totalRows >= gridRows:
          break
        let maxExtraCols = if emptyCols < spareNew - extraRows: emptyCols else: spareNew - extraRows
        let rowArea = totalRows * gridCols
        let colStep = gridRows - totalRows
        var extraCols = 0
        if rowArea < totalContainers:
          let neededCols = (totalContainers - rowArea + colStep - 1) div colStep
          extraCols = neededCols - colIdx
          if extraCols < 0:
            extraCols = 0
        if extraCols <= maxExtraCols:
          let totalCols = colIdx + extraCols
          if totalCols < gridCols:
            let corrodedArea = rowArea + totalCols * colStep
            if corrodedArea < bestCorroded:
              bestCorroded = corrodedArea

  return bestCorroded

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  var rowCoords: array[maxContainers, int]
  var colCoords: array[maxContainers, int]

  for caseIdx in 0 ..< testCount:
    let gridRows = nextInt(inputData, scanPos)
    let gridCols = nextInt(inputData, scanPos)
    let existingCount = nextInt(inputData, scanPos)
    let newCount = nextInt(inputData, scanPos)
    for i in 0 ..< existingCount:
      rowCoords[i] = nextInt(inputData, scanPos)
      colCoords[i] = nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
    let answer = solveCase(gridRows, gridCols, existingCount, newCount, rowCoords, colCoords)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
