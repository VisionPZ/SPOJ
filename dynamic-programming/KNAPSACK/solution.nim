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
let capacity = nextInt(inputData, scanPos)
let itemCount = nextInt(inputData, scanPos)
var bestValue = repeat(0, capacity + 1)

for _ in 1 .. itemCount:
  let itemSize = nextInt(inputData, scanPos)
  let itemValue = nextInt(inputData, scanPos)
  var cap = capacity
  while cap >= itemSize:
    let candidate = bestValue[cap - itemSize] + itemValue
    if candidate > bestValue[cap]:
      bestValue[cap] = candidate
    cap = cap - 1

stdout.write $bestValue[capacity] & "\n"
