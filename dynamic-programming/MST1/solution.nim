{.push checks: off.}
{.passC: "-O3".}

import tables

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

var memo = initTable[int, int]()

proc minSteps(value: int): int =
  if value <= 1:
    return 0
  if memo.hasKey(value):
    return memo[value]
  let viaTwo = (value mod 2) + 1 + minSteps(value div 2)
  let viaThree = (value mod 3) + 1 + minSteps(value div 3)
  let best = if viaTwo < viaThree: viaTwo else: viaThree
  memo[value] = best
  return best

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for caseIdx in 1 .. caseCount:
  let startValue = nextInt(inputData, scanPos)
  outputBuffer.add "Case "
  outputBuffer.add $caseIdx
  outputBuffer.add ": "
  outputBuffer.add $minSteps(startValue)
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
