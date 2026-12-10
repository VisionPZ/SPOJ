{.push checks: off.}
{.passC: "-O3".}

const modulus = 1111111111'i64
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

let targetIndex = int64(nextInt(inputData, scanPos))
let degreeValue = nextInt(inputData, scanPos)
var coefficients = newSeq[int64](degreeValue + 1)
for coefficientIndex in 0 .. degreeValue:
  coefficients[coefficientIndex] = int64(nextInt(inputData, scanPos))

proc evaluatePolynomial(argument: int64): int64 =
  var value: int64 = 0
  var coefficientIndex = coefficients.len - 1
  while coefficientIndex >= 0:
    value = (value * argument + coefficients[coefficientIndex]) mod modulus
    coefficientIndex -= 1
  return value

proc fibonacciPair(indexValue: int64): (int64, int64) =
  if indexValue == 0:
    return (0'i64, 1'i64)
  let (earlierValue, laterValue) = fibonacciPair(indexValue shr 1)
  let doubledValue = (earlierValue * ((2 * laterValue - earlierValue + modulus) mod modulus)) mod modulus
  let squaredValue = (earlierValue * earlierValue + laterValue * laterValue) mod modulus
  if (indexValue and 1) == 1:
    return (squaredValue, (doubledValue + squaredValue) mod modulus)
  return (doubledValue, squaredValue)

var sequenceValues = newSeq[int64](degreeValue + 3)
sequenceValues[0] = 1
sequenceValues[1] = 1
for stepIndex in 2 .. degreeValue + 2:
  sequenceValues[stepIndex] = (sequenceValues[stepIndex - 1] +
      sequenceValues[stepIndex - 2] + evaluatePolynomial(int64(stepIndex))) mod modulus

var differenceRow = sequenceValues
while differenceRow.len > 2:
  for indexValue in 0 .. differenceRow.len - 2:
    var difference = differenceRow[indexValue + 1] - differenceRow[indexValue]
    if difference < 0:
      difference = difference + modulus
    differenceRow[indexValue] = difference
  differenceRow.setLen(differenceRow.len - 1)
let startDifferenceZero = differenceRow[0]
let startDifferenceOne = differenceRow[1]

let shiftedIndex = targetIndex + int64(degreeValue) + 1
let laterFibonacci = fibonacciPair(shiftedIndex)
let earlierFibonacci = fibonacciPair(shiftedIndex - 1)
let homogeneousValue = (startDifferenceZero * earlierFibonacci[0] +
    startDifferenceOne * laterFibonacci[0]) mod modulus

let valueCount = 2 * degreeValue + 1
var polynomialValues = newSeq[int64](valueCount)
for indexValue in 0 .. valueCount - 1:
  polynomialValues[indexValue] = evaluatePolynomial(targetIndex + 2 + int64(indexValue))

var forcingSum: int64 = 0
var activeWidth = valueCount
for orderValue in 0 .. degreeValue:
  forcingSum = forcingSum + polynomialValues[orderValue]
  if forcingSum >= modulus:
    forcingSum = forcingSum - modulus
  for indexValue in 0 .. activeWidth - 2:
    var difference = polynomialValues[indexValue + 1] - polynomialValues[indexValue]
    if difference < 0:
      difference = difference + modulus
    polynomialValues[indexValue] = difference
  activeWidth -= 1

var answerValue = homogeneousValue - forcingSum
if answerValue < 0:
  answerValue = answerValue + modulus

var outputBuffer = ""
outputBuffer.add $answerValue
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
