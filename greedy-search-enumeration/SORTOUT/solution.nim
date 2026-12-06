{.push checks: off.}
{.passC: "-O3".}

const alphabetSize = 26
const letterBase = ord('a')
const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1

var childNodes = newSeq[array[alphabetSize, int32]](1)
var terminalCounts = newSeq[int32](1)
var subtreeCounts = newSeq[int32](1)
var prefixCounts = newSeq[array[alphabetSize, int32]](1)
for letterIndex in 0 .. alphabetSize - 1:
  childNodes[0][letterIndex] = -1

proc newNode(): int =
  var emptyChildren: array[alphabetSize, int32]
  var emptyPrefix: array[alphabetSize, int32]
  for letterIndex in 0 .. alphabetSize - 1:
    emptyChildren[letterIndex] = -1
  childNodes.add emptyChildren
  terminalCounts.add 0
  subtreeCounts.add 0
  prefixCounts.add emptyPrefix
  return childNodes.len - 1

let wordCount = nextInt(inputData, scanPos)
let queryCount = nextInt(inputData, scanPos)

for wordIndex in 0 .. wordCount - 1:
  skipSpace(inputData, scanPos)
  var node = 0
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    let letterIndex = int(inputData[scanPos]) - letterBase
    let nextNode = childNodes[node][letterIndex]
    if nextNode == -1:
      let createdNode = newNode()
      childNodes[node][letterIndex] = int32(createdNode)
      node = createdNode
    else:
      node = int(nextNode)
    subtreeCounts[node] += 1
    scanPos += 1
  terminalCounts[node] += 1

for node in 0 .. childNodes.len - 1:
  var running: int32 = 0
  for letterIndex in 0 .. alphabetSize - 1:
    let childNode = childNodes[node][letterIndex]
    if childNode != -1:
      running += subtreeCounts[childNode]
    prefixCounts[node][letterIndex] = running

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for queryIndex in 0 .. queryCount - 1:
  skipSpace(inputData, scanPos)
  var node = 0
  var answer: int64 = 0
  var alive = true
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    let letterIndex = int(inputData[scanPos]) - letterBase
    if letterIndex > 0:
      answer += int64(prefixCounts[node][letterIndex - 1])
    answer += int64(terminalCounts[node])
    let nextNode = childNodes[node][letterIndex]
    if nextNode == -1:
      alive = false
      break
    node = int(nextNode)
    scanPos += 1
  if alive:
    answer += int64(terminalCounts[node])
  appendOutput($answer)
  appendOutput("\n")
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    scanPos += 1

stdout.write outputBuffer
outputBuffer.setLen 0
