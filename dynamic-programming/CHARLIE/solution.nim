{.push checks: off.}
{.passC: "-O3".}

const
  primeMod = 10007'i64
  maxCells = 100
  fanIn = 5
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

type
  Matrix = array[maxCells * maxCells, int64]
  RowAccum = array[maxCells, int64]
  SourceTable = array[maxCells * fanIn, int]
  BeltVector = array[maxCells, int64]

var
  powerMatrix: Matrix
  scratchMatrix: Matrix
  rowSum: RowAccum
  sourceCells: SourceTable
  beltState: BeltVector

proc nextInt(buffer: string, scanPos: var int): int64 =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var isNegative = false
  if scanPos < totalLength and buffer[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0'i64
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10'i64 + int64(int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc normalizeMod(rawValue: int64): int64 =
  var remainder = rawValue mod primeMod
  if remainder < 0'i64:
    remainder += primeMod
  result = remainder

proc modPow(baseValue: int64, exponent: int64): int64 =
  var factor = normalizeMod(baseValue)
  var expLeft = exponent
  var power = 1'i64
  while expLeft > 0'i64:
    if (expLeft and 1'i64) != 0'i64:
      power = (power * factor) mod primeMod
    factor = (factor * factor) mod primeMod
    expLeft = expLeft shr 1
  result = power

proc squareMatrix(current: var Matrix, scratch: var Matrix, accum: var RowAccum, cellCount: int) =
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    for colIdx in 0 ..< cellCount:
      accum[colIdx] = 0'i64
    for midIdx in 0 ..< cellCount:
      let leftVal = current[rowBase + midIdx]
      if leftVal == 0'i64:
        continue
      let midBase = midIdx * cellCount
      for colIdx in 0 ..< cellCount:
        accum[colIdx] += leftVal * current[midBase + colIdx]
    for colIdx in 0 ..< cellCount:
      scratch[rowBase + colIdx] = accum[colIdx] mod primeMod
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = scratch[entryIdx]

proc multiplyByBase(current: var Matrix, scratch: var Matrix, sources: SourceTable, cellCount: int) =
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    let srcBase = rowIdx * fanIn
    let baseZero = sources[srcBase] * cellCount
    let baseOne = sources[srcBase + 1] * cellCount
    let baseTwo = sources[srcBase + 2] * cellCount
    let baseThree = sources[srcBase + 3] * cellCount
    let baseFour = sources[srcBase + 4] * cellCount
    for colIdx in 0 ..< cellCount:
      let totalSum = current[baseZero + colIdx] +
                     current[baseOne + colIdx] +
                     current[baseTwo + colIdx] +
                     current[baseThree + colIdx] +
                     current[baseFour + colIdx]
      scratch[rowBase + colIdx] = totalSum mod primeMod
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = scratch[entryIdx]

proc raiseTransition(current: var Matrix, scratch: var Matrix, accum: var RowAccum, sources: SourceTable, cellCount: int, stepCount: int64) =
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = 0'i64
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    let srcBase = rowIdx * fanIn
    for edgeIdx in 0 ..< fanIn:
      current[rowBase + sources[srcBase + edgeIdx]] = 1'i64
  var topBit = 0
  var probe = stepCount shr 1
  while probe > 0'i64:
    inc topBit
    probe = probe shr 1
  for bitPos in countdown(topBit - 1, 0):
    squareMatrix(current, scratch, accum, cellCount)
    if (stepCount and (1'i64 shl bitPos)) != 0'i64:
      multiplyByBase(current, scratch, sources, cellCount)

proc solveLinearSystem(matrix: var Matrix, rhs: var BeltVector, cellCount: int) =
  for colIdx in 0 ..< cellCount:
    var pivotRow = colIdx
    let pivotBaseDiag = colIdx * cellCount + colIdx
    if matrix[pivotBaseDiag] == 0'i64:
      for candidateRow in colIdx + 1 ..< cellCount:
        if matrix[candidateRow * cellCount + colIdx] != 0'i64:
          pivotRow = candidateRow
          break
    let colRowBase = colIdx * cellCount
    if pivotRow != colIdx:
      let pivotRowBase = pivotRow * cellCount
      for swapCol in colIdx ..< cellCount:
        swap(matrix[colRowBase + swapCol], matrix[pivotRowBase + swapCol])
      swap(rhs[colIdx], rhs[pivotRow])
    let pivotInv = modPow(matrix[pivotBaseDiag], primeMod - 2'i64)
    matrix[pivotBaseDiag] = 1'i64
    for scaleCol in colIdx + 1 ..< cellCount:
      matrix[colRowBase + scaleCol] = (matrix[colRowBase + scaleCol] * pivotInv) mod primeMod
    rhs[colIdx] = (rhs[colIdx] * pivotInv) mod primeMod
    for targetRow in 0 ..< cellCount:
      if targetRow == colIdx:
        continue
      let targetBase = targetRow * cellCount
      let factor = matrix[targetBase + colIdx]
      if factor == 0'i64:
        continue
      matrix[targetBase + colIdx] = 0'i64
      for elimCol in colIdx + 1 ..< cellCount:
        var nextEntry = matrix[targetBase + elimCol] - ((factor * matrix[colRowBase + elimCol]) mod primeMod)
        if nextEntry < 0'i64:
          nextEntry += primeMod
        matrix[targetBase + elimCol] = nextEntry
      var nextRhs = rhs[targetRow] - ((factor * rhs[colIdx]) mod primeMod)
      if nextRhs < 0'i64:
        nextRhs += primeMod
      rhs[targetRow] = nextRhs

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  var inputData = newStringOfCap(1 shl 14)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')
  var scanPos = 0
  let cellCount = int(nextInt(inputData, scanPos))
  let beltCount = nextInt(inputData, scanPos)
  for rowIdx in 0 ..< cellCount:
    let srcBase = rowIdx * fanIn
    for edgeIdx in 0 ..< fanIn:
      sourceCells[srcBase + edgeIdx] = int(nextInt(inputData, scanPos)) - 1
  for cellIdx in 0 ..< cellCount:
    beltState[cellIdx] = normalizeMod(nextInt(inputData, scanPos))
  if beltCount > 1'i64:
    raiseTransition(powerMatrix, scratchMatrix, rowSum, sourceCells, cellCount, beltCount - 1'i64)
    solveLinearSystem(powerMatrix, beltState, cellCount)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for cellIdx in 0 ..< cellCount:
    if cellIdx > 0:
      outputBuffer.add(' ')
    outputBuffer.add($beltState[cellIdx])
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
  outputBuffer.add('\n')
  flushOutput(outputBuffer)

main()
