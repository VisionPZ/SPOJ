{.push checks: off.}
{.passC: "-O3".}

const
  modulus = 1000000009'i64
  matrixSize = 6
  matrixBits = 61
  firstDigitValue = 48

type
  SquareMatrix = array[matrixSize, array[matrixSize, int64]]
  StateVector = array[matrixSize, int64]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value

proc multiplyMatrices(leftMatrix, rightMatrix: SquareMatrix): SquareMatrix =
  for rowIndex in 0 ..< matrixSize:
    for columnIndex in 0 ..< matrixSize:
      var accumulator = 0'i64
      for innerIndex in 0 ..< matrixSize:
        accumulator = (accumulator + leftMatrix[rowIndex][innerIndex] * rightMatrix[innerIndex][columnIndex]) mod modulus
      result[rowIndex][columnIndex] = accumulator

proc multiplyMatrixVector(matrix: SquareMatrix, vector: StateVector): StateVector =
  for rowIndex in 0 ..< matrixSize:
    var accumulator = 0'i64
    for innerIndex in 0 ..< matrixSize:
      accumulator = (accumulator + matrix[rowIndex][innerIndex] * vector[innerIndex]) mod modulus
    result[rowIndex] = accumulator

const baseValues: array[matrixSize, int64] = [12'i64, 16'i64, 23'i64, 29'i64, 41'i64, 56'i64]

var matrixPowers: array[matrixBits, SquareMatrix]

var companionMatrix: SquareMatrix
companionMatrix[0][0] = 2
companionMatrix[0][2] = modulus - 1
companionMatrix[0][4] = modulus - 1
companionMatrix[0][5] = 1
for index in 1 ..< matrixSize:
  companionMatrix[index][index - 1] = 1
matrixPowers[0] = companionMatrix
for bitIndex in 1 ..< matrixBits:
  matrixPowers[bitIndex] = multiplyMatrices(matrixPowers[bitIndex - 1], matrixPowers[bitIndex - 1])

let caseCount = int(nextInt(inputData, scanPos))
var outputBuffer = ""
for caseIndex in 0 ..< caseCount:
  let sectorCount = nextInt(inputData, scanPos)
  var answer = 0'i64
  if sectorCount <= 10:
    answer = baseValues[int(sectorCount) - 5]
  else:
    var stateVector: StateVector = [56'i64, 41'i64, 29'i64, 23'i64, 16'i64, 12'i64]
    var exponent = sectorCount - 10
    var bitIndex = 0
    while exponent > 0:
      if (exponent and 1) == 1:
        stateVector = multiplyMatrixVector(matrixPowers[bitIndex], stateVector)
      exponent = exponent shr 1
      bitIndex += 1
    answer = stateVector[0]
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
