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
  var nimSum = 0
  var allPilesSingle = true
  for pileIndex in 0 .. pileCount - 1:
    let candyCount = nextInt(inputData, scanPos)
    nimSum = nimSum xor candyCount
    if candyCount > 1:
      allPilesSingle = false
  if allPilesSingle:
    if pileCount mod 2 == 0:
      appendOutput("John\n")
    else:
      appendOutput("Brother\n")
  else:
    if nimSum != 0:
      appendOutput("John\n")
    else:
      appendOutput("Brother\n")
stdout.write outputBuffer
outputBuffer.setLen 0
