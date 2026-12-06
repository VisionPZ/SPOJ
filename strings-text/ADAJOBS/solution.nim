{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const alphabetSize = 26
const noNode = -1'i32
const infiniteTime = 1'i32 shl 30
const letterBase = ord('a')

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

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1

let queryCount = nextInt(inputData, scanPos)
var queryKinds = newSeq[uint8](queryCount)
var wordStarts = newSeq[int](queryCount)
var wordLengths = newSeq[int](queryCount)
var totalInsertedLength = 0
var maximumWordLength = 0

for queryIndex in 0 .. queryCount - 1:
  queryKinds[queryIndex] = uint8(nextInt(inputData, scanPos))
  skipSpace(inputData, scanPos)
  let start = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos += 1
  let length = scanPos - start
  wordStarts[queryIndex] = start
  wordLengths[queryIndex] = length
  if length > maximumWordLength:
    maximumWordLength = length
  if queryKinds[queryIndex] == 0:
    totalInsertedLength += length

var transitions = newSeq[array[alphabetSize, int32]](totalInsertedLength + 1)
for nodeIndex in 0 .. totalInsertedLength:
  for letterIndex in 0 .. alphabetSize - 1:
    transitions[nodeIndex][letterIndex] = noNode

var failure = newSeq[int32](totalInsertedLength + 1)
var ownInsertTime = newSeq[int32](totalInsertedLength + 1)
var bestInsertTime = newSeq[int32](totalInsertedLength + 1)
for nodeIndex in 0 .. totalInsertedLength:
  ownInsertTime[nodeIndex] = infiniteTime
  bestInsertTime[nodeIndex] = infiniteTime

var nodeCount = 1

for queryIndex in 0 .. queryCount - 1:
  if queryKinds[queryIndex] != 0:
    continue
  var node = 0
  let start = wordStarts[queryIndex]
  for offset in 0 .. wordLengths[queryIndex] - 1:
    let letter = int(inputData[start + offset]) - letterBase
    let nextNode = transitions[node][letter]
    if nextNode == noNode:
      transitions[node][letter] = int32(nodeCount)
      node = nodeCount
      nodeCount += 1
    else:
      node = int(nextNode)
  if int32(queryIndex) < ownInsertTime[node]:
    ownInsertTime[node] = int32(queryIndex)

var queue = newSeq[int32](nodeCount)
var head = 0
var tail = 0
for letterIndex in 0 .. alphabetSize - 1:
  let child = transitions[0][letterIndex]
  if child == noNode:
    transitions[0][letterIndex] = 0
  else:
    failure[child] = 0
    queue[tail] = child
    tail += 1

while head < tail:
  let node = int(queue[head])
  head += 1
  let parent = int(failure[node])
  var best = ownInsertTime[node]
  if bestInsertTime[parent] < best:
    best = bestInsertTime[parent]
  bestInsertTime[node] = best
  for letterIndex in 0 .. alphabetSize - 1:
    let child = transitions[node][letterIndex]
    if child == noNode:
      transitions[node][letterIndex] = transitions[parent][letterIndex]
    else:
      failure[child] = transitions[parent][letterIndex]
      queue[tail] = child
      tail += 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for queryIndex in 0 .. queryCount - 1:
  if queryKinds[queryIndex] != 1:
    continue
  var node = 0
  var found = false
  let start = wordStarts[queryIndex]
  let time = int32(queryIndex)
  for offset in 0 .. wordLengths[queryIndex] - 1:
    let letter = int(inputData[start + offset]) - letterBase
    node = int(transitions[node][letter])
    if bestInsertTime[node] < time:
      found = true
      break
  if found:
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")

stdout.write outputBuffer
outputBuffer.setLen 0
