{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 17
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const maxRows = 40
const chunkBits = 10
const chunkSize = 1 shl chunkBits
const chunkMask = chunkSize - 1
const directThreshold = 40

type PolyPair = object
  prevPoly: uint64
  currPoly: uint64

type PolyTriple = object
  prevPoly: uint64
  currPoly: uint64
  nextPoly: uint64

var inputData = ""
var scanPos = 0
var outputBuffer = ""
var rowPolys: array[maxRows, uint64]
var tableLow: array[chunkSize, PolyPair]
var tableMid: array[chunkSize, PolyTriple]
var tableHigh: array[chunkSize, PolyPair]

proc loadAllInput() =
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + gotBytes)
    copyMem(addr inputData[oldLen], addr chunk[0], gotBytes)

proc nextInt64(): int64 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    value = value * 10 + int64(code - firstDigitValue)
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendAnswer(isPossible: bool) {.inline.} =
  if isPossible:
    outputBuffer.add "YES\n"
  else:
    outputBuffer.add "NO\n"
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc polyDegree(poly: uint64): int {.inline.} =
  if poly == 0'u64:
    return -1
  var value = poly
  var degree = 0
  if value >= (1'u64 shl 32):
    value = value shr 32
    degree += 32
  if value >= (1'u64 shl 16):
    value = value shr 16
    degree += 16
  if value >= (1'u64 shl 8):
    value = value shr 8
    degree += 8
  if value >= (1'u64 shl 4):
    value = value shr 4
    degree += 4
  if value >= (1'u64 shl 2):
    value = value shr 2
    degree += 2
  if value >= (1'u64 shl 1):
    inc degree
  degree

proc polyMod(dividend, modulus: uint64, modDegree: int): uint64 =
  var remainder = dividend
  while true:
    let degree = polyDegree(remainder)
    if degree < modDegree:
      return remainder
    remainder = remainder xor (modulus shl (degree - modDegree))

proc polyGcd(firstPoly, secondPoly: uint64): uint64 =
  var leftPoly = firstPoly
  var rightPoly = secondPoly
  while rightPoly != 0'u64:
    let remainder = polyMod(leftPoly, rightPoly, polyDegree(rightPoly))
    leftPoly = rightPoly
    rightPoly = remainder
  leftPoly

proc polyMulByX(poly, modulus, modBit: uint64): uint64 {.inline.} =
  result = poly shl 1
  if (result and modBit) != 0'u64:
    result = result xor modulus

proc polyMulMod(leftPoly, rightPoly, modulus, modBit: uint64): uint64 {.inline.} =
  var shifted = leftPoly
  var factor = rightPoly
  var product: uint64 = 0
  while factor != 0'u64:
    if (factor and 1'u64) != 0'u64:
      product = product xor shifted
    shifted = shifted shl 1
    if (shifted and modBit) != 0'u64:
      shifted = shifted xor modulus
    factor = factor shr 1
  product

proc squarePair(pair: PolyPair, modulus, modBit: uint64): PolyPair {.inline.} =
  let prevSq = polyMulMod(pair.prevPoly, pair.prevPoly, modulus, modBit)
  let currSq = polyMulMod(pair.currPoly, pair.currPoly, modulus, modBit)
  result.prevPoly = polyMulByX(prevSq, modulus, modBit)
  result.currPoly = prevSq xor currSq

proc evalRecurrencePoly(stepCount, modulus, modBit: uint64): uint64 =
  if stepCount == 0'u64:
    return 1'u64
  var prevPoly: uint64 = 0
  var currPoly: uint64 = 1
  var bitPos = 63
  while ((stepCount shr bitPos) and 1'u64) == 0'u64:
    dec bitPos
  while bitPos >= 0:
    let prevSq = polyMulMod(prevPoly, prevPoly, modulus, modBit)
    let currSq = polyMulMod(currPoly, currPoly, modulus, modBit)
    var nextPrev = polyMulByX(prevSq, modulus, modBit)
    var nextCurr = prevSq xor currSq
    if ((stepCount shr bitPos) and 1'u64) != 0'u64:
      let stepNext = polyMulByX(nextCurr, modulus, modBit) xor nextPrev
      nextPrev = nextCurr
      nextCurr = stepNext
    prevPoly = nextPrev
    currPoly = nextCurr
    dec bitPos
  currPoly

proc buildChunkTables(modulus, modBit: uint64) =
  var xPoly: uint64 = 2
  if (xPoly and modBit) != 0'u64:
    xPoly = xPoly xor modulus
  tableLow[0] = PolyPair(prevPoly: 0'u64, currPoly: 1'u64)
  tableLow[1] = PolyPair(prevPoly: 1'u64, currPoly: xPoly)
  for idx in 2 ..< chunkSize:
    let prevEntry = tableLow[idx - 1]
    let nextCurr = polyMulByX(prevEntry.currPoly, modulus, modBit) xor prevEntry.prevPoly
    tableLow[idx] = PolyPair(prevPoly: prevEntry.currPoly, currPoly: nextCurr)

  var midStep = tableLow[1]
  for idx in 0 ..< chunkBits:
    midStep = squarePair(midStep, modulus, modBit)
  let midTrace = polyMulByX(midStep.prevPoly, modulus, modBit)
  tableMid[0] = PolyTriple(prevPoly: 0'u64, currPoly: 1'u64, nextPoly: 1'u64)
  tableMid[1] = PolyTriple(
    prevPoly: midStep.prevPoly,
    currPoly: midStep.currPoly,
    nextPoly: midStep.currPoly xor midTrace
  )
  for idx in 2 ..< chunkSize:
    let entryOne = tableMid[idx - 1]
    let entryTwo = tableMid[idx - 2]
    let nextPrev = polyMulMod(midTrace, entryOne.prevPoly, modulus, modBit) xor entryTwo.prevPoly
    let nextCurr = polyMulMod(midTrace, entryOne.currPoly, modulus, modBit) xor entryTwo.currPoly
    let nextCorner = nextCurr xor polyMulByX(nextPrev, modulus, modBit)
    tableMid[idx] = PolyTriple(prevPoly: nextPrev, currPoly: nextCurr, nextPoly: nextCorner)

  var highStep = midStep
  for idx in 0 ..< chunkBits:
    highStep = squarePair(highStep, modulus, modBit)
  let highTrace = polyMulByX(highStep.prevPoly, modulus, modBit)
  tableHigh[0] = PolyPair(prevPoly: 0'u64, currPoly: 1'u64)
  tableHigh[1] = PolyPair(prevPoly: highStep.prevPoly, currPoly: highStep.currPoly)
  for idx in 2 ..< chunkSize:
    let entryOne = tableHigh[idx - 1]
    let entryTwo = tableHigh[idx - 2]
    let nextPrev = polyMulMod(highTrace, entryOne.prevPoly, modulus, modBit) xor entryTwo.prevPoly
    let nextCurr = polyMulMod(highTrace, entryOne.currPoly, modulus, modBit) xor entryTwo.currPoly
    tableHigh[idx] = PolyPair(prevPoly: nextPrev, currPoly: nextCurr)

proc buildCharPoly(height: int): uint64 =
  var prevPoly: uint64 = 0
  var currPoly: uint64 = 1
  for idx in 0 ..< height:
    let nextPoly = currPoly xor (currPoly shl 1) xor prevPoly
    prevPoly = currPoly
    currPoly = nextPoly
  currPoly

proc solveSingleRow(length: int64, redCount: int): bool =
  var rhsParity = 0
  var sumParity = 0
  for idx in 0 ..< redCount:
    let rowVal = nextInt64()
    let colVal = nextInt64()
    let dist = length - colVal
    let rem = dist mod 3
    if rem != 2:
      rhsParity = rhsParity xor 1
    if rem == 1:
      sumParity = sumParity xor 1
  let targetParity = int((length - 1) and 1)
  let lengthRem = length mod 3
  if lengthRem == 2:
    return (rhsParity == 0) and (sumParity == targetParity)
  if lengthRem == 0:
    return sumParity == targetParity
  (rhsParity xor sumParity) == targetParity

proc solveSingleColumn(length: int64, redCount: int): bool =
  var rhsParity = 0
  var sumParity = 0
  for idx in 0 ..< redCount:
    let rowVal = nextInt64()
    let colVal = nextInt64()
    let dist = length - rowVal
    let rem = dist mod 3
    if rem != 2:
      rhsParity = rhsParity xor 1
    if rem == 1:
      sumParity = sumParity xor 1
  let targetParity = int((length - 1) and 1)
  let lengthRem = length mod 3
  if lengthRem == 2:
    return (rhsParity == 0) and (sumParity == targetParity)
  if lengthRem == 0:
    return sumParity == targetParity
  (rhsParity xor sumParity) == targetParity

proc solveCase(): bool =
  let rows = nextInt64()
  let cols = nextInt64()
  let redCount = int(nextInt64())
  if rows == 1 and cols == 1:
    for idx in 0 ..< redCount:
      discard nextInt64()
      discard nextInt64()
    return redCount == 0
  if rows == 1:
    return solveSingleRow(cols, redCount)
  if cols == 1:
    return solveSingleColumn(rows, redCount)

  let transposed = rows > cols
  let height = if transposed: int(cols) else: int(rows)
  let width = if transposed: uint64(rows) else: uint64(cols)
  if redCount == 0:
    return true

  let charPoly = buildCharPoly(height)
  let charBit = 1'u64 shl height
  let widthPoly = evalRecurrencePoly(width, charPoly, charBit)
  let gcdPoly = polyGcd(charPoly, widthPoly)
  if gcdPoly == 1'u64:
    for idx in 0 ..< redCount:
      discard nextInt64()
      discard nextInt64()
    return true

  let gcdDegree = polyDegree(gcdPoly)
  let gcdBit = 1'u64 shl gcdDegree
  var prevRowPoly: uint64 = 0
  var currRowPoly: uint64 = 1
  for rowIdx in 0 ..< height:
    rowPolys[rowIdx] = currRowPoly
    let nextRowPoly = polyMulByX(currRowPoly, gcdPoly, gcdBit) xor currRowPoly xor prevRowPoly
    prevRowPoly = currRowPoly
    currRowPoly = nextRowPoly

  var syndrome: uint64 = 0
  if redCount <= directThreshold:
    for idx in 0 ..< redCount:
      let firstCoord = int(nextInt64()) - 1
      let secondCoord = int(nextInt64()) - 1
      let rowIdx = if transposed: secondCoord else: firstCoord
      let colIdx = if transposed: firstCoord else: secondCoord
      let colPoly = evalRecurrencePoly(uint64(colIdx), gcdPoly, gcdBit)
      syndrome = syndrome xor polyMulMod(colPoly, rowPolys[rowIdx], gcdPoly, gcdBit)
  else:
    buildChunkTables(gcdPoly, gcdBit)
    for idx in 0 ..< redCount:
      let firstCoord = int(nextInt64()) - 1
      let secondCoord = int(nextInt64()) - 1
      let rowIdx = if transposed: secondCoord else: firstCoord
      let colIdx = if transposed: firstCoord else: secondCoord
      let lowEntry = tableLow[colIdx and chunkMask]
      let midEntry = tableMid[(colIdx shr chunkBits) and chunkMask]
      let highEntry = tableHigh[colIdx shr (chunkBits * 2)]
      let blendedCurr =
        polyMulMod(lowEntry.currPoly, midEntry.currPoly, gcdPoly, gcdBit) xor
        polyMulMod(lowEntry.prevPoly, midEntry.prevPoly, gcdPoly, gcdBit)
      let blendedPrev =
        polyMulMod(lowEntry.currPoly, midEntry.prevPoly, gcdPoly, gcdBit) xor
        polyMulMod(lowEntry.prevPoly, midEntry.nextPoly, gcdPoly, gcdBit)
      let colPoly =
        polyMulMod(blendedCurr, highEntry.currPoly, gcdPoly, gcdBit) xor
        polyMulMod(blendedPrev, highEntry.prevPoly, gcdPoly, gcdBit)
      syndrome = syndrome xor polyMulMod(colPoly, rowPolys[rowIdx], gcdPoly, gcdBit)
  syndrome == 0'u64

proc main() =
  loadAllInput()
  let caseCount = int(nextInt64())
  for idx in 0 ..< caseCount:
    appendAnswer(solveCase())
  flushOutput()

main()
