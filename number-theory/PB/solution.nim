{.push checks: off.}
{.passC: "-O3".}

import math

const moduloValue = 10007
const exponentModulus = moduloValue - 1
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

proc modPow(baseValue, exponentValue, modulusValue: int): int =
  var resultValue = 1
  var reducedBase = baseValue mod modulusValue
  var remaining = exponentValue
  while remaining > 0:
    if (remaining and 1) != 0:
      resultValue = (resultValue * reducedBase) mod modulusValue
    reducedBase = (reducedBase * reducedBase) mod modulusValue
    remaining = remaining shr 1
  return resultValue

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let nValue = nextInt(inputData, scanPos)
  let baseValue = nValue + 1
  let reducedBase = baseValue mod moduloValue
  var answer = 0
  if reducedBase == 0:
    answer = 0
  else:
    let reducedExponent = (nValue - 1) mod exponentModulus
    answer = modPow(reducedBase, reducedExponent, moduloValue)
  appendOutput($answer)
  appendOutput("\n")

stdout.write outputBuffer