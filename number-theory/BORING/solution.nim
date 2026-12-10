{.push checks: off.}
{.passC: "-O3".}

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc multiplyMod(leftValue: int64, rightValue: int64, modulusValue: int64): int64 =
  var product: int64
  {.emit: "`product` = (long long)((unsigned __int128)`leftValue` * (unsigned __int128)`rightValue` % (unsigned __int128)`modulusValue`);".}
  return product

proc powerMod(baseValue: int64, exponentValue: int64, modulusValue: int64): int64 =
  var powerResult = 1'i64
  var baseCopy = baseValue mod modulusValue
  var exponentCopy = exponentValue
  while exponentCopy > 0:
    if (exponentCopy and 1'i64) != 0:
      powerResult = multiplyMod(powerResult, baseCopy, modulusValue)
    baseCopy = multiplyMod(baseCopy, baseCopy, modulusValue)
    exponentCopy = exponentCopy shr 1
  return powerResult

let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let factorialIndex = int64(nextInt(inputData, scanPos))
  let primeModulus = int64(nextInt(inputData, scanPos))
  if factorialIndex >= primeModulus:
    appendOutput("0\n")
    continue
  let missingCount = primeModulus - 1 - factorialIndex
  var chunkProduct = 1'i64
  var factorialResidue = 1'i64
  var factorValue = 1'i64
  while factorValue <= missingCount:
    if chunkProduct <= high(int64) div factorValue:
      chunkProduct = chunkProduct * factorValue
    else:
      factorialResidue = multiplyMod(factorialResidue, chunkProduct, primeModulus)
      chunkProduct = factorValue
    factorValue += 1
  factorialResidue = multiplyMod(factorialResidue, chunkProduct, primeModulus)
  let inverseValue = powerMod(factorialResidue, primeModulus - 2, primeModulus)
  var answer = primeModulus - inverseValue
  if (missingCount and 1'i64) != 0:
    answer = inverseValue
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
