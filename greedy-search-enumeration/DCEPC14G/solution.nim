{.push checks: off.}
{.passC: "-O3".}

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

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let pileCount = nextInt(inputData, scanPos)
  var coinCounts = newSeq[int64](pileCount)
  for pileIndex in 0 .. pileCount - 1:
    coinCounts[pileIndex] = int64(nextInt(inputData, scanPos))
  var nimSum: int64 = 0
  for pileIndex in 0 .. pileCount - 1:
    let maxRemoval = int64(nextInt(inputData, scanPos))
    nimSum = nimSum xor (coinCounts[pileIndex] mod (maxRemoval + 1))
  if nimSum != 0:
    appendOutput("Amit")
  else:
    appendOutput("Mishra")
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
