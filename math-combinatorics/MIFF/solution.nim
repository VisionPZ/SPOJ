{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const maxDirectPrime = 3000000000'i64
const wordBits = 64
const wordShift = 6
const wordBitMask = 63

proc readAllStdin(): string =
  result = newString(0)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt64(inputData: string; scanPos: var int; hasToken: var bool): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLen:
    hasToken = false
    return 0
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + int64(int(ch) - firstDigitValue)
    inc scanPos
  hasToken = true
  result = if isNegative: -value else: value

proc normalizeMod(rawValue, primeMod: int64): int64 {.inline.} =
  var remainder = rawValue mod primeMod
  if remainder < 0:
    remainder += primeMod
  result = remainder

proc mulModSafe(leftVal, rightVal, primeMod: int64): int64 =
  var total: int64 = 0
  var addend = leftVal
  var multiplier = rightVal
  while multiplier > 0:
    if (multiplier and 1) != 0:
      let spaceLeft = primeMod - addend
      if total >= spaceLeft:
        total -= spaceLeft
      else:
        total += addend
    let doubleSpace = primeMod - addend
    if addend >= doubleSpace:
      addend -= doubleSpace
    else:
      addend += addend
    multiplier = multiplier shr 1
  result = total

proc modInverse(value, primeMod: int64): int64 =
  var lowRem = value
  var highRem = primeMod
  var prevCoeff: int64 = 1
  var currCoeff: int64 = 0
  while lowRem > 1:
    let quotient = highRem div lowRem
    let nextRem = highRem - quotient * lowRem
    highRem = lowRem
    lowRem = nextRem
    let nextCoeff = currCoeff - quotient * prevCoeff
    currCoeff = prevCoeff
    prevCoeff = nextCoeff
  if prevCoeff < 0:
    prevCoeff += primeMod
  result = prevCoeff

proc flushIfFull(outputBuffer: var string; forceFlush: bool) {.inline.} =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solveBinaryMatrix(
  dim: int;
  inputData: string;
  scanPos: var int;
  leftBits: var seq[uint64];
  rightBits: var seq[uint64];
  outputBuffer: var string
) =
  let wordsPerRow = (dim + wordBits - 1) shr wordShift
  let totalWords = dim * wordsPerRow
  if leftBits.len < totalWords:
    leftBits.setLen(totalWords)
  if rightBits.len < totalWords:
    rightBits.setLen(totalWords)
  for wordIdx in 0 ..< totalWords:
    leftBits[wordIdx] = 0'u64
    rightBits[wordIdx] = 0'u64
  var hasToken = false
  for rowIdx in 0 ..< dim:
    let rowBase = rowIdx * wordsPerRow
    rightBits[rowBase + (rowIdx shr wordShift)] = 1'u64 shl (rowIdx and wordBitMask)
    for colIdx in 0 ..< dim:
      let cellVal = nextInt64(inputData, scanPos, hasToken)
      if (cellVal and 1) != 0:
        let wordOffset = rowBase + (colIdx shr wordShift)
        leftBits[wordOffset] = leftBits[wordOffset] or (1'u64 shl (colIdx and wordBitMask))
  var isSingular = false
  for pivotIdx in 0 ..< dim:
    let pivotWord = pivotIdx shr wordShift
    let pivotMask = 1'u64 shl (pivotIdx and wordBitMask)
    var foundRow = pivotIdx
    while foundRow < dim and (leftBits[foundRow * wordsPerRow + pivotWord] and pivotMask) == 0'u64:
      inc foundRow
    if foundRow == dim:
      isSingular = true
      break
    let pivotBase = pivotIdx * wordsPerRow
    if foundRow != pivotIdx:
      let foundBase = foundRow * wordsPerRow
      for wordIdx in pivotWord ..< wordsPerRow:
        swap(leftBits[pivotBase + wordIdx], leftBits[foundBase + wordIdx])
      for wordIdx in 0 ..< wordsPerRow:
        swap(rightBits[pivotBase + wordIdx], rightBits[foundBase + wordIdx])
    for rowIdx in 0 ..< dim:
      if rowIdx == pivotIdx:
        continue
      let rowBase = rowIdx * wordsPerRow
      if (leftBits[rowBase + pivotWord] and pivotMask) != 0'u64:
        for wordIdx in pivotWord ..< wordsPerRow:
          leftBits[rowBase + wordIdx] = leftBits[rowBase + wordIdx] xor leftBits[pivotBase + wordIdx]
        for wordIdx in 0 ..< wordsPerRow:
          rightBits[rowBase + wordIdx] = rightBits[rowBase + wordIdx] xor rightBits[pivotBase + wordIdx]
  if isSingular:
    outputBuffer.add("singular\n")
    flushIfFull(outputBuffer, false)
    return
  for rowIdx in 0 ..< dim:
    let rowBase = rowIdx * wordsPerRow
    for colIdx in 0 ..< dim:
      let bitVal = (rightBits[rowBase + (colIdx shr wordShift)] shr (colIdx and wordBitMask)) and 1'u64
      outputBuffer.add(char(firstDigitValue + int(bitVal)))
      outputBuffer.add(' ')
    outputBuffer.add('\n')
    flushIfFull(outputBuffer, false)

proc solvePrimeMatrix(
  dim: int;
  primeMod: int64;
  inputData: string;
  scanPos: var int;
  matrix: var seq[int64];
  swapRow: var seq[int];
  outputBuffer: var string
) =
  let totalCells = dim * dim
  if matrix.len < totalCells:
    matrix.setLen(totalCells)
  if swapRow.len < dim:
    swapRow.setLen(dim)
  var hasToken = false
  for cellIdx in 0 ..< totalCells:
    let rawVal = nextInt64(inputData, scanPos, hasToken)
    matrix[cellIdx] = normalizeMod(rawVal, primeMod)
  let useDirectMul = primeMod <= maxDirectPrime
  var isSingular = false
  for pivotIdx in 0 ..< dim:
    var foundRow = pivotIdx
    while foundRow < dim and matrix[foundRow * dim + pivotIdx] == 0:
      inc foundRow
    if foundRow == dim:
      isSingular = true
      break
    swapRow[pivotIdx] = foundRow
    let pivotBase = pivotIdx * dim
    if foundRow != pivotIdx:
      let foundBase = foundRow * dim
      for colIdx in 0 ..< dim:
        swap(matrix[pivotBase + colIdx], matrix[foundBase + colIdx])
    let invPivot = modInverse(matrix[pivotBase + pivotIdx], primeMod)
    matrix[pivotBase + pivotIdx] = 1
    if useDirectMul:
      for colIdx in 0 ..< dim:
        let cellVal = matrix[pivotBase + colIdx]
        if cellVal != 0:
          matrix[pivotBase + colIdx] = (cellVal * invPivot) mod primeMod
      for rowIdx in 0 ..< dim:
        if rowIdx == pivotIdx:
          continue
        let rowBase = rowIdx * dim
        let factor = matrix[rowBase + pivotIdx]
        if factor == 0:
          continue
        matrix[rowBase + pivotIdx] = 0
        let negFactor = primeMod - factor
        for colIdx in 0 ..< dim:
          matrix[rowBase + colIdx] = (matrix[rowBase + colIdx] + negFactor * matrix[pivotBase + colIdx]) mod primeMod
    else:
      for colIdx in 0 ..< dim:
        let cellVal = matrix[pivotBase + colIdx]
        if cellVal != 0:
          matrix[pivotBase + colIdx] = mulModSafe(cellVal, invPivot, primeMod)
      for rowIdx in 0 ..< dim:
        if rowIdx == pivotIdx:
          continue
        let rowBase = rowIdx * dim
        let factor = matrix[rowBase + pivotIdx]
        if factor == 0:
          continue
        matrix[rowBase + pivotIdx] = 0
        for colIdx in 0 ..< dim:
          let pivotVal = matrix[pivotBase + colIdx]
          if pivotVal != 0:
            let product = mulModSafe(factor, pivotVal, primeMod)
            var diff = matrix[rowBase + colIdx] - product
            if diff < 0:
              diff += primeMod
            matrix[rowBase + colIdx] = diff
  if isSingular:
    outputBuffer.add("singular\n")
    flushIfFull(outputBuffer, false)
    return
  for pivotIdx in countdown(dim - 1, 0):
    let targetCol = swapRow[pivotIdx]
    if targetCol != pivotIdx:
      for rowIdx in 0 ..< dim:
        let rowBase = rowIdx * dim
        swap(matrix[rowBase + pivotIdx], matrix[rowBase + targetCol])
  for rowIdx in 0 ..< dim:
    let rowBase = rowIdx * dim
    for colIdx in 0 ..< dim:
      outputBuffer.add($matrix[rowBase + colIdx])
      outputBuffer.add(' ')
    outputBuffer.add('\n')
    flushIfFull(outputBuffer, false)

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  var hasToken = false
  var firstBlock = true
  var leftBits: seq[uint64] = @[]
  var rightBits: seq[uint64] = @[]
  var matrix: seq[int64] = @[]
  var swapRow: seq[int] = @[]
  var outputBuffer = newString(0)
  while true:
    let dimVal = nextInt64(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let primeMod = nextInt64(inputData, scanPos, hasToken)
    if not hasToken or (dimVal == 0 and primeMod == 0):
      break
    if not firstBlock:
      outputBuffer.add('\n')
    firstBlock = false
    let dim = int(dimVal)
    if primeMod == 2:
      solveBinaryMatrix(dim, inputData, scanPos, leftBits, rightBits, outputBuffer)
    else:
      solvePrimeMatrix(dim, primeMod, inputData, scanPos, matrix, swapRow, outputBuffer)
  flushIfFull(outputBuffer, true)

main()
