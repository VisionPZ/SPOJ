{.push checks: off.}
{.passC: "-O3".}

import strutils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxTunnelCount = 50
const outputDecimals = 9

var harmonicPrefix: array[maxTunnelCount + 1, float64]
for countIdx in 1..maxTunnelCount:
  var partialSum = 0.0
  for termIdx in countdown(countIdx, 1):
    partialSum += 1.0 / float64(termIdx)
  harmonicPrefix[countIdx] = partialSum

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value

var outputBuffer = ""

proc formatExpected(value: float64): string =
  result = formatFloat(value, ffDecimal, outputDecimals)
  var endIndex = result.len - 1
  while endIndex > 0 and result[endIndex] == '0' and result[endIndex - 1] != '.':
    endIndex -= 1
  result.setLen(endIndex + 1)

proc appendLine(text: string) =
  outputBuffer.add text
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = int(nextInt(inputData, scanPos))
for caseIdx in 0..<caseCount:
  let tunnelCount = int(nextInt(inputData, scanPos))
  let firstTunnelLength = nextInt(inputData, scanPos)
  var otherTunnelsSum: int64 = 0
  for idx in 1..<tunnelCount:
    otherTunnelsSum += nextInt(inputData, scanPos)
  let otherCountFloat = float64(tunnelCount - 1)
  let sharedFactor = 2.0 * (otherCountFloat / float64(tunnelCount)) * harmonicPrefix[tunnelCount - 2]
  let firstLengthFloat = float64(firstTunnelLength)
  let otherSumFloat = float64(otherTunnelsSum)
  let totalLengthFloat = float64(firstTunnelLength + otherTunnelsSum)
  let expectedLength = firstLengthFloat + otherSumFloat / otherCountFloat + totalLengthFloat * sharedFactor
  appendLine(formatExpected(expectedLength))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
