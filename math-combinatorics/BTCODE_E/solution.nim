{.push checks: off.}
{.passC: "-O3".}

const moduloValue = 1000000007'i64
const maxDegree = 1000
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc powerModulo(baseValue: int64, exponentValue: int64): int64 =
  var base = baseValue mod moduloValue
  if base < 0:
    base += moduloValue
  var exponent = exponentValue
  var product = 1'i64
  while exponent > 0:
    if (exponent and 1) == 1:
      product = (product * base) mod moduloValue
    base = (base * base) mod moduloValue
    exponent = exponent shr 1
  return product

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if negative:
    return -value
  return value

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var factorial: array[maxDegree + 1, int64]
var inverseFactorial: array[maxDegree + 1, int64]
factorial[0] = 1'i64
for index in 1..maxDegree:
  factorial[index] = (factorial[index - 1] * int64(index)) mod moduloValue
inverseFactorial[maxDegree] = powerModulo(factorial[maxDegree], moduloValue - 2)
for index in countdown(maxDegree - 1, 0):
  inverseFactorial[index] = (inverseFactorial[index + 1] * int64(index + 1)) mod moduloValue

var differences: array[maxDegree + 1, int64]
var newtonCoefficients: array[maxDegree + 1, int64]
var coefficients: array[maxDegree + 1, int64]

var scanPos = 0
let caseCount = int(nextInt(inputData, scanPos))

for caseIndex in 0..<caseCount:
  let degree = int(nextInt(inputData, scanPos))
  var startMod = nextInt(inputData, scanPos) mod moduloValue
  if startMod < 0:
    startMod += moduloValue
  var stepMod = nextInt(inputData, scanPos) mod moduloValue
  if stepMod < 0:
    stepMod += moduloValue

  for index in 0..degree:
    var sampleValue = nextInt(inputData, scanPos) mod moduloValue
    if sampleValue < 0:
      sampleValue += moduloValue
    differences[index] = sampleValue

  let inverseStep = powerModulo(stepMod, moduloValue - 2)
  var inverseStepPower = 1'i64
  for order in 0..degree:
    let scaled = (differences[0] * inverseFactorial[order]) mod moduloValue
    newtonCoefficients[order] = (scaled * inverseStepPower) mod moduloValue
    inverseStepPower = (inverseStepPower * inverseStep) mod moduloValue
    let limit = degree - order
    for index in 0..<limit:
      var delta = differences[index + 1] - differences[index]
      if delta < 0:
        delta += moduloValue
      differences[index] = delta

  coefficients[0] = newtonCoefficients[degree]
  var currentDegree = 0
  for order in countdown(degree - 1, 0):
    let rootValue = (startMod + int64(order) * stepMod) mod moduloValue
    let negRoot = if rootValue == 0: 0'i64 else: moduloValue - rootValue
    coefficients[currentDegree + 1] = coefficients[currentDegree]
    for index in countdown(currentDegree, 1):
      coefficients[index] = (coefficients[index - 1] + negRoot * coefficients[index]) mod moduloValue
    coefficients[0] = (newtonCoefficients[order] + negRoot * coefficients[0]) mod moduloValue
    currentDegree += 1

  for index in 0..degree:
    if index > 0:
      outputBuffer.add ' '
    outputBuffer.add $coefficients[index]
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

flushOutput()
