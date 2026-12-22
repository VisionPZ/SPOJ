{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const digitSlots = 1005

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
  return value

proc nextTower(data: string, pos: var int, tower: var string) =
  while pos < data.len and data[pos] != 'B' and data[pos] != 'W':
    inc pos
  tower.setLen 0
  while pos < data.len and (data[pos] == 'B' or data[pos] == 'W'):
    tower.add data[pos]
    inc pos

var outputBuffer = ""

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let towerCount = nextInt(inputData, scanPos)
  var valueDigits: array[0 .. digitSlots - 1, int]
  var maxExponent = 0
  var towerText = ""
  for towerIndex in 0 ..< towerCount:
    nextTower(inputData, scanPos, towerText)
    let towerLength = towerText.len
    let firstColor = towerText[0]
    var leadingRun = 1
    while leadingRun < towerLength and towerText[leadingRun] == firstColor:
      inc leadingRun
    if leadingRun == towerLength:
      if firstColor == 'B':
        valueDigits[0] += towerLength
      else:
        valueDigits[0] -= towerLength
    else:
      if firstColor == 'B':
        valueDigits[0] += leadingRun - 1
        valueDigits[1] += 1
        for index in leadingRun + 1 .. towerLength - 1:
          let exponent = index - leadingRun + 1
          if towerText[index] == 'B':
            inc valueDigits[exponent]
          else:
            dec valueDigits[exponent]
      else:
        valueDigits[0] -= leadingRun - 1
        valueDigits[1] -= 1
        for index in leadingRun + 1 .. towerLength - 1:
          let exponent = index - leadingRun + 1
          if towerText[index] == 'W':
            dec valueDigits[exponent]
          else:
            inc valueDigits[exponent]
      if towerLength - leadingRun > maxExponent:
        maxExponent = towerLength - leadingRun
  for exponent in countdown(maxExponent, 1):
    let coefficient = valueDigits[exponent]
    if coefficient != 0:
      var carry = coefficient div 2
      if coefficient < 0 and coefficient mod 2 != 0:
        dec carry
      valueDigits[exponent] = coefficient - 2 * carry
      valueDigits[exponent - 1] += carry
  var danielWins = false
  if valueDigits[0] > 0:
    danielWins = true
  elif valueDigits[0] == 0:
    for exponent in 1 .. maxExponent:
      if valueDigits[exponent] != 0:
        danielWins = true
        break
  if danielWins:
    outputBuffer.add "Win"
  else:
    outputBuffer.add "Loss"
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
