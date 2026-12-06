{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let scenarioCount = nextInt(inputData, scanPos)
var offers: seq[int]
var outputBuffer = ""

for scenarioIdx in 1 .. scenarioCount:
  let targetStamps = nextInt(inputData, scanPos)
  let friendCount = nextInt(inputData, scanPos)
  offers.setLen friendCount
  var totalAvailable = 0'i64
  for friendIdx in 0 ..< friendCount:
    let offer = nextInt(inputData, scanPos)
    offers[friendIdx] = offer
    totalAvailable = totalAvailable + int64(offer)
  outputBuffer.add "Scenario #"
  outputBuffer.add $scenarioIdx
  outputBuffer.add ":\n"
  if totalAvailable < int64(targetStamps):
    outputBuffer.add "impossible\n\n"
  else:
    offers.sort(system.cmp[int])
    var collected = 0'i64
    var friendsUsed = 0
    var offerIdx = friendCount - 1
    while offerIdx >= 0 and collected < int64(targetStamps):
      collected = collected + int64(offers[offerIdx])
      friendsUsed = friendsUsed + 1
      offerIdx = offerIdx - 1
    outputBuffer.add $friendsUsed
    outputBuffer.add "\n\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
