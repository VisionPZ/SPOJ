{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 18

proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)

proc allRootsInside(coefficients: seq[float64], degree: int): bool =
  var current = coefficients
  var currentDegree = degree
  while currentDegree > 0:
    if abs(current[0]) >= abs(current[currentDegree]):
      return false
    var reduced = newSeq[float64](currentDegree)
    let leadingValue = current[currentDegree]
    let constantValue = current[0]
    for coefficientIndex in 1 .. currentDegree:
      reduced[coefficientIndex - 1] = leadingValue * current[coefficientIndex] - constantValue * current[currentDegree - coefficientIndex]
    current = reduced
    currentDegree = currentDegree - 1
  return true

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = parseInt(nextToken(inputData, scanPos))
var outputBuffer = ""
for caseIndex in 0 ..< caseCount:
  let degree = parseInt(nextToken(inputData, scanPos))
  var coefficients = newSeq[float64](degree + 1)
  for coefficientIndex in 0 .. degree:
    coefficients[coefficientIndex] = parseFloat(nextToken(inputData, scanPos))
  if allRootsInside(coefficients, degree):
    outputBuffer.add '1'
  else:
    outputBuffer.add '0'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
