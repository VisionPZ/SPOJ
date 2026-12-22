{.push checks: off.}
{.passC: "-O3".}

const maxPileValue = 10000000
const halfMax = maxPileValue shr 1
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var oddGrundy = newSeq[int32](halfMax)
var primeCount: int32 = 0
var oddIdx = 1
var oddNum = 3
while oddNum * oddNum < maxPileValue:
  if oddGrundy[oddIdx] == 0:
    primeCount += 1
    oddGrundy[oddIdx] = primeCount
    var multIdx = (oddNum * oddNum) shr 1
    while multIdx < halfMax:
      if oddGrundy[multIdx] == 0:
        oddGrundy[multIdx] = primeCount
      multIdx += oddNum
  oddIdx += 1
  oddNum += 2
while oddIdx < halfMax:
  if oddGrundy[oddIdx] == 0:
    primeCount += 1
    oddGrundy[oddIdx] = primeCount
  oddIdx += 1

var inputData = ""
while true:
  let prevLength = inputData.len
  inputData.setLen(prevLength + flushBlockBytes)
  let bytesRead = readBuffer(stdin, addr inputData[prevLength], flushBlockBytes)
  if bytesRead <= 0:
    inputData.setLen(prevLength)
    break
  if bytesRead < flushBlockBytes:
    inputData.setLen(prevLength + bytesRead)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseStep in 0..<caseCount:
  let pileCount = nextInt(inputData, scanPos)
  var nimSum: int32 = 0
  for pileStep in 0..<pileCount:
    let pileSize = nextInt(inputData, scanPos)
    if (pileSize and 1) != 0:
      nimSum = nimSum xor oddGrundy[pileSize shr 1]
  if nimSum != 0:
    appendOutput("Bahl\n")
  else:
    appendOutput("Debnath\n")

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
