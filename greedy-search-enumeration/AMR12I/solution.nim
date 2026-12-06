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

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1
  var word = ""
  while pos < data.len and data[pos] != ' ' and data[pos] != '\n' and data[pos] != '\r' and data[pos] != '\t':
    word.add data[pos]
    pos += 1
  return word

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let soldierCount = nextInt(inputData, scanPos)
  let strokeWidth = nextInt(inputData, scanPos)
  let colorText = nextWord(inputData, scanPos)
  var strokeCount = 0
  var longestRun = 0
  var runStart = 0
  while runStart < soldierCount:
    var runEnd = runStart + 1
    while runEnd < soldierCount and colorText[runEnd] == colorText[runStart]:
      runEnd += 1
    let runLength = runEnd - runStart
    if runLength > longestRun:
      longestRun = runLength
    strokeCount += (runLength + strokeWidth - 1) div strokeWidth
    runStart = runEnd
  if longestRun < strokeWidth:
    appendOutput("-1\n")
  else:
    appendOutput($strokeCount)
    outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
