{.push checks: off.}
{.passC: "-O3".}

const modPrime = 10007
const maxRocks = 10
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

var factorialTable: array[modPrime, int]
var invFactorialTable: array[modPrime, int]

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc powerMod(baseValue, exponentValue: int): int =
  var baseTerm = baseValue mod modPrime
  var expTerm = exponentValue
  var product = 1
  while expTerm > 0:
    if (expTerm and 1) != 0:
      product = (product * baseTerm) mod modPrime
    baseTerm = (baseTerm * baseTerm) mod modPrime
    expTerm = expTerm shr 1
  result = product

proc initFactorials() =
  factorialTable[0] = 1
  for stepIndex in 1 ..< modPrime:
    factorialTable[stepIndex] = (factorialTable[stepIndex - 1] * stepIndex) mod modPrime
  invFactorialTable[modPrime - 1] = powerMod(factorialTable[modPrime - 1], modPrime - 2)
  var stepIndex = modPrime - 1
  while stepIndex >= 1:
    invFactorialTable[stepIndex - 1] = (invFactorialTable[stepIndex] * stepIndex) mod modPrime
    dec stepIndex

proc binomialSmall(totalDigit, chooseDigit: int): int {.inline.} =
  if chooseDigit < 0 or chooseDigit > totalDigit:
    return 0
  let numVal = factorialTable[totalDigit]
  let denVal = (invFactorialTable[chooseDigit] * invFactorialTable[totalDigit - chooseDigit]) mod modPrime
  result = (numVal * denVal) mod modPrime

proc binomialMod(totalSteps, chooseSteps: int): int =
  var remTotal = totalSteps
  var remChoose = chooseSteps
  var ways = 1
  while remTotal > 0 or remChoose > 0:
    let totalDigit = remTotal mod modPrime
    let chooseDigit = remChoose mod modPrime
    if chooseDigit > totalDigit:
      return 0
    ways = (ways * binomialSmall(totalDigit, chooseDigit)) mod modPrime
    if ways == 0:
      return 0
    remTotal = remTotal div modPrime
    remChoose = remChoose div modPrime
  result = ways

proc countPaths(startRow, startCol, targetRow, targetCol: int): int =
  let rowDelta = targetRow - startRow
  let colDelta = targetCol - startCol
  if rowDelta < 0 or colDelta < 0:
    return 0
  let deltaSum = rowDelta + colDelta
  if (deltaSum mod 3) != 0:
    return 0
  let totalSteps = deltaSum div 3
  let downTwoCount = rowDelta - totalSteps
  let rightTwoCount = colDelta - totalSteps
  if downTwoCount < 0 or rightTwoCount < 0:
    return 0
  result = binomialMod(totalSteps, downTwoCount)

proc solveAll() =
  initFactorials()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var pointRows: array[maxRocks + 1, int]
  var pointCols: array[maxRocks + 1, int]
  var waysToPoint: array[maxRocks + 1, int]
  for caseIndex in 1 .. caseCount:
    var boardHeight = 0
    var boardWidth = 0
    var rockCount = 0
    if not readNextInt(inputData, scanPos, boardHeight):
      break
    if not readNextInt(inputData, scanPos, boardWidth):
      break
    if not readNextInt(inputData, scanPos, rockCount):
      break
    var activeCount = 0
    for rockIndex in 0 ..< rockCount:
      var rockRow = 0
      var rockCol = 0
      discard readNextInt(inputData, scanPos, rockRow)
      discard readNextInt(inputData, scanPos, rockCol)
      if rockRow >= 1 and rockCol >= 1 and rockRow <= boardHeight and rockCol <= boardWidth:
        if (rockRow != 1 or rockCol != 1) and (rockRow != boardHeight or rockCol != boardWidth):
          pointRows[activeCount] = rockRow
          pointCols[activeCount] = rockCol
          inc activeCount
    for insertIndex in 1 ..< activeCount:
      let keyRow = pointRows[insertIndex]
      let keyCol = pointCols[insertIndex]
      var shiftIndex = insertIndex - 1
      while shiftIndex >= 0 and (pointRows[shiftIndex] > keyRow or (pointRows[shiftIndex] == keyRow and pointCols[shiftIndex] > keyCol)):
        pointRows[shiftIndex + 1] = pointRows[shiftIndex]
        pointCols[shiftIndex + 1] = pointCols[shiftIndex]
        dec shiftIndex
      pointRows[shiftIndex + 1] = keyRow
      pointCols[shiftIndex + 1] = keyCol
    pointRows[activeCount] = boardHeight
    pointCols[activeCount] = boardWidth
    for targetIndex in 0 .. activeCount:
      let targetRow = pointRows[targetIndex]
      let targetCol = pointCols[targetIndex]
      var ways = countPaths(1, 1, targetRow, targetCol)
      for prevIndex in 0 ..< targetIndex:
        let prevWays = waysToPoint[prevIndex]
        if prevWays != 0:
          let bridgeWays = countPaths(pointRows[prevIndex], pointCols[prevIndex], targetRow, targetCol)
          if bridgeWays != 0:
            ways -= (prevWays * bridgeWays) mod modPrime
            if ways < 0:
              ways += modPrime
      waysToPoint[targetIndex] = ways
    outputBuffer.add("Case #")
    outputBuffer.add($caseIndex)
    outputBuffer.add(": ")
    outputBuffer.add($waysToPoint[activeCount])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solveAll()
