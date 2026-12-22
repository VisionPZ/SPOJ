{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18

var inputData = ""
var totalBytes = 0
while true:
  inputData.setLen(totalBytes + readChunkBytes)
  let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
  if bytesRead <= 0:
    inputData.setLen(totalBytes)
    break
  totalBytes += bytesRead

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  if pos >= data.len:
    return -1
  var isNegative = false
  if data[pos] == '-':
    isNegative = true
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  if isNegative:
    return -value
  return value

var outputBuffer = ""

proc appendAnswer(answer: int) =
  outputBuffer.add($answer)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

var parentOf: seq[int] = @[]
var maxDepth: seq[int] = @[]

while true:
  let fortressCount = nextInt(inputData, scanPos)
  if fortressCount < 0:
    break
  if fortressCount <= 1:
    appendAnswer(0)
    continue
  if fortressCount + 1 > parentOf.len:
    parentOf.setLen(fortressCount + 1)
    maxDepth.setLen(fortressCount + 1)
  maxDepth[1] = 0
  for node in 2..fortressCount:
    parentOf[node] = nextInt(inputData, scanPos)
    maxDepth[node] = 0
  var diameter = 0
  for node in countdown(fortressCount, 2):
    let parentNode = parentOf[node]
    let branchLength = maxDepth[node] + 1
    let pathThroughParent = maxDepth[parentNode] + branchLength
    if pathThroughParent > diameter:
      diameter = pathThroughParent
    if branchLength > maxDepth[parentNode]:
      maxDepth[parentNode] = branchLength
  appendAnswer((diameter + 1) div 2)

if outputBuffer.len > 0:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
