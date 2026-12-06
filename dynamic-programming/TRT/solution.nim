{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48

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
let treatCount = nextInt(inputData, scanPos)
var values = newSeq[int](treatCount)
for idx in 0 ..< treatCount:
  values[idx] = nextInt(inputData, scanPos)

var bestRevenue = newSeq[int](treatCount)
for idx in 0 ..< treatCount:
  bestRevenue[idx] = treatCount * values[idx]

for span in 2 .. treatCount:
  let age = treatCount - span + 1
  for leftIdx in 0 .. treatCount - span:
    let rightIdx = leftIdx + span - 1
    let takeLeft = age * values[leftIdx] + bestRevenue[leftIdx + 1]
    let takeRight = age * values[rightIdx] + bestRevenue[leftIdx]
    bestRevenue[leftIdx] = if takeLeft > takeRight: takeLeft else: takeRight

stdout.write $bestRevenue[0] & "\n"
