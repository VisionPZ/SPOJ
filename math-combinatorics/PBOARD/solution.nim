{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const modulus = 10007
const matrixSize = 4
const flushBlockBytes = 1 shl 16

type Matrix = array[matrixSize, array[matrixSize, int]]

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  if scanPos >= inputData.len or inputData[scanPos] notin {'0'..'9'}:
    return -1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc multiply(left, right: Matrix): Matrix =
  for row in 0..<matrixSize:
    for column in 0..<matrixSize:
      var total = 0
      for k in 0..<matrixSize:
        total = (total + left[row][k] * right[k][column]) mod modulus
      result[row][column] = total

proc applyMatrix(matrix: Matrix, vector: array[matrixSize, int]): array[matrixSize, int] =
  for row in 0..<matrixSize:
    var total = 0
    for k in 0..<matrixSize:
      total = (total + matrix[row][k] * vector[k]) mod modulus
    result[row] = total

const baseAnswers = [1, 4, 16, 56]

var powers: array[31, Matrix]
powers[0][0][0] = 4
powers[0][0][2] = modulus - 8
powers[0][0][3] = modulus - 4
powers[0][1][0] = 1
powers[0][2][1] = 1
powers[0][3][2] = 1
for level in 1..30:
  powers[level] = multiply(powers[level - 1], powers[level - 1])

proc boardAnswer(boardSize: int): int =
  if boardSize < matrixSize:
    return baseAnswers[boardSize]
  var vector = [baseAnswers[3], baseAnswers[2], baseAnswers[1], baseAnswers[0]]
  var exponent = boardSize - 3
  var level = 0
  while exponent > 0:
    if (exponent and 1) == 1:
      vector = applyMatrix(powers[level], vector)
    exponent = exponent shr 1
    inc level
  vector[0]

var outputBuffer = ""
proc emit(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  let boardSize = nextInt()
  if boardSize < 0:
    break
  emit(boardAnswer(boardSize))
stdout.write outputBuffer
