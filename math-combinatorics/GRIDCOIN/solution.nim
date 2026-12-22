{.push checks: off.}
{.passC: "-O3".}

const modulusValue: int64 = 1000000007
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    inc pos
  value

proc powerMod(base: int64, exponent: int64): int64 =
  var accumulated: int64 = 1
  var squared = base mod modulusValue
  var remaining = exponent
  while remaining > 0:
    if (remaining and 1) == 1:
      accumulated = accumulated * squared mod modulusValue
    squared = squared * squared mod modulusValue
    remaining = remaining shr 1
  accumulated

let caseCount = nextInt(inputData, scanPos)
var caseRows = newSeq[int](caseCount)
var caseColumns = newSeq[int](caseCount)
var caseCoins = newSeq[int](caseCount)
var maxCells = 0
for caseIndex in 0..<caseCount:
  let rows = nextInt(inputData, scanPos)
  let columns = nextInt(inputData, scanPos)
  let coins = nextInt(inputData, scanPos)
  caseRows[caseIndex] = rows
  caseColumns[caseIndex] = columns
  caseCoins[caseIndex] = coins
  if rows * columns > maxCells:
    maxCells = rows * columns

var factorialTable = newSeq[int64](maxCells + 1)
var inverseFactorial = newSeq[int64](maxCells + 1)
factorialTable[0] = 1
for value in 1..maxCells:
  factorialTable[value] = factorialTable[value - 1] * int64(value) mod modulusValue
inverseFactorial[maxCells] = powerMod(factorialTable[maxCells], modulusValue - 2)
var value = maxCells
while value > 0:
  inverseFactorial[value - 1] = inverseFactorial[value] * int64(value) mod modulusValue
  dec value

proc combination(total: int, chosen: int): int64 =
  if chosen < 0 or chosen > total:
    return 0
  var product = factorialTable[total] * inverseFactorial[chosen] mod modulusValue
  product = product * inverseFactorial[total - chosen] mod modulusValue
  product

var outputBuffer = ""
for caseIndex in 0..<caseCount:
  let rows = caseRows[caseIndex]
  let columns = caseColumns[caseIndex]
  let coins = caseCoins[caseIndex]
  var answer: int64 = 0
  if coins >= rows and coins >= columns:
    for emptyRows in 0..rows:
      let keptRows = rows - emptyRows
      if keptRows * columns < coins:
        break
      let rowChoice = combination(rows, emptyRows)
      var emptyColumns = 0
      while emptyColumns <= columns:
        let keptColumns = columns - emptyColumns
        let cellCount = keptRows * keptColumns
        if cellCount < coins:
          break
        var term = rowChoice * combination(columns, emptyColumns) mod modulusValue
        term = term * combination(cellCount, coins) mod modulusValue
        if ((emptyRows + emptyColumns) and 1) == 1:
          answer -= term
          if answer < 0:
            answer += modulusValue
        else:
          answer += term
          if answer >= modulusValue:
            answer -= modulusValue
        inc emptyColumns
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0
