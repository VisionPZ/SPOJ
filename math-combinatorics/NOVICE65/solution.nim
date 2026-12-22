{.push checks: off.}
{.passC: "-O3".}

const
  maxArraySize = 15
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

proc readNextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  var parsedValue = 0
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return parsedValue

proc buildBinomialTable(): array[maxArraySize + 1, array[maxArraySize + 1, int64]] =
  for row in 0..maxArraySize:
    result[row][0] = 1'i64
    result[row][row] = 1'i64
    for col in 1..<row:
      result[row][col] = result[row - 1][col - 1] + result[row - 1][col]

proc countMultisetDerangements(
  freqTable: array[maxArraySize + 1, int],
  arrayLength: int,
  binomTable: array[maxArraySize + 1, array[maxArraySize + 1, int64]]
): int64 =
  var polyCoeffs: array[maxArraySize + 1, int64]
  var nextCoeffs: array[maxArraySize + 1, int64]
  polyCoeffs[0] = 1'i64
  var currentDegree = 0
  for elemValue in 0..<arrayLength:
    let blockCount = freqTable[elemValue]
    if blockCount == 0:
      continue
    let nextDegree = currentDegree + blockCount
    for degIdx in 0..nextDegree:
      nextCoeffs[degIdx] = 0'i64
    for offset in 0..blockCount:
      var factorCoeff = binomTable[blockCount][offset]
      if ((blockCount - offset) and 1) != 0:
        factorCoeff = -factorCoeff
      for prevDeg in 0..currentDegree:
        let combinedDeg = prevDeg + offset
        nextCoeffs[combinedDeg] += polyCoeffs[prevDeg] * factorCoeff * binomTable[combinedDeg][offset]
    for degIdx in 0..nextDegree:
      polyCoeffs[degIdx] = nextCoeffs[degIdx]
    currentDegree = nextDegree
  var totalCount = 0'i64
  for degIdx in 0..currentDegree:
    totalCount += polyCoeffs[degIdx]
  return totalCount

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

let binomTable = buildBinomialTable()
var scanPos = 0
var outputBuffer = ""
let testCount = readNextInt(inputData, scanPos)

for caseIdx in 0..<testCount:
  let arrayLength = readNextInt(inputData, scanPos)
  var freqTable: array[maxArraySize + 1, int]
  var maxFreq = 0
  for elemIdx in 0..<arrayLength:
    let elemValue = readNextInt(inputData, scanPos)
    inc freqTable[elemValue]
    if freqTable[elemValue] > maxFreq:
      maxFreq = freqTable[elemValue]
  let answer =
    if maxFreq * 2 > arrayLength:
      0'i64
    else:
      countMultisetDerangements(freqTable, arrayLength, binomTable)
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
