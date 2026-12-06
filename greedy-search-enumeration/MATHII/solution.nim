{.push checks: off.}
{.passC: "-O3".}

import math
import tables

const flushBlockBytes = 1 shl 17
const inverseBound = 400000

var inverseTable: array[inverseBound + 1, float64]

proc buildInverseTable() =
  var divisorValue = 1
  while divisorValue <= inverseBound:
    inverseTable[divisorValue] = 1.0 / float64(divisorValue)
    divisorValue += 1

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

proc integerSquareRoot(value: int64): int64 =
  var guess = int64(sqrt(float(value)))
  while (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess > value:
    guess -= 1
  return guess

proc integerCubeRoot(value: int64): int64 =
  var guess = int64(pow(float(value), 1.0 / 3.0))
  while (guess + 1) * (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess * guess > value:
    guess -= 1
  return guess

proc fastQuotient(numerator: int64, denominator: int64): int64 {.inline.} =
  var guess = int64(float64(numerator) * inverseTable[int(denominator)])
  let product = guess * denominator
  if product > numerator:
    guess -= 1
  elif product + denominator <= numerator:
    guess += 1
  return guess

proc tripleCount(limitValue: int64): int64 =
  let smallestBound = integerCubeRoot(limitValue)
  var answer: int64 = 0
  var smallest: int64 = 1
  while smallest <= smallestBound:
    let reducedValue = limitValue div smallest
    let middleBound = integerSquareRoot(reducedValue)
    answer = answer + 1 + 3 * (fastQuotient(reducedValue, smallest) - smallest)
    var quotientSum: int64 = 0
    var middle: int64 = smallest + 1
    while middle <= middleBound:
      quotientSum = quotientSum + fastQuotient(reducedValue, middle)
      middle += 1
    let middleCount = middleBound - smallest
    let middleSum = (smallest + 1 + middleBound) * middleCount div 2
    answer = answer + 3 * middleCount + 6 * quotientSum - 6 * middleSum
    smallest += 1
  return answer

buildInverseTable()

var answerCache = initTable[int64, int64]()

var caseIndex = 0
while scanPos < inputData.len:
  let limitValue = nextInt(inputData, scanPos)
  if limitValue < 1:
    continue
  caseIndex += 1
  let key = int64(limitValue)
  if answerCache.hasKey(key):
    appendOutput("Case " & $caseIndex & ": " & $answerCache[key])
  else:
    let computed = tripleCount(key)
    answerCache[key] = computed
    appendOutput("Case " & $caseIndex & ": " & $computed)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
