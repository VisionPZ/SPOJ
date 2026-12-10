{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInteger(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1'i64
  if pos < data.len and data[pos] == '-':
    signValue = -1'i64
    pos += 1
  var magnitudeValue = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    magnitudeValue = magnitudeValue * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return signValue * magnitudeValue

proc hasNextInteger(data: string, pos: int): bool =
  var scanIndex = pos
  while scanIndex < data.len and (data[scanIndex] < '0' or data[scanIndex] > '9') and data[scanIndex] != '-':
    scanIndex += 1
  return scanIndex < data.len

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

const numeratorPrompt = "Please enter numerator: "
const denominatorPrompt = "Please enter denominator: "
const zeroDenominatorMessage = "The denominator can't be zero!"
const zeroQuotientText = "0.000000"
const resultPrefix = "Result: "
const resultSeparator = " / "
const resultEquals = " = "

while hasNextInteger(inputData, scanPos):
  let numeratorValue = nextInteger(inputData, scanPos)
  if not hasNextInteger(inputData, scanPos):
    break
  let denominatorValue = nextInteger(inputData, scanPos)
  appendOutput(numeratorPrompt)
  appendOutput(denominatorPrompt)
  if denominatorValue == 0:
    appendOutput(zeroDenominatorMessage)
  else:
    appendOutput(resultPrefix)
    appendOutput($numeratorValue)
    appendOutput(resultSeparator)
    appendOutput($denominatorValue)
    appendOutput(resultEquals)
    if numeratorValue == 0:
      appendOutput(zeroQuotientText)
    else:
      let quotientValue = float(numeratorValue) / float(denominatorValue)
      appendOutput(formatFloat(quotientValue, ffDecimal, 6))
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
