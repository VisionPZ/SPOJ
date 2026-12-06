{.push checks: off.}
{.passC: "-O3".}

import bitops

const flushBlockBytes = 1 shl 17
const wordBits = 64
const allBitsOn = not uint64(0)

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

proc storeWordState(presentBits: seq[uint64], blockTree: var seq[int32], blockBase: int, wordIndex: int) =
  var node = blockBase + wordIndex
  if presentBits[wordIndex] == allBitsOn:
    blockTree[node] = 0
  else:
    blockTree[node] = 1
  node = node div 2
  while node >= 1:
    blockTree[node] = blockTree[2 * node] + blockTree[2 * node + 1]
    node = node div 2

proc firstAbsentValue(presentBits: seq[uint64], blockTree: seq[int32], blockBase: int): int =
  var node = 1
  while node < blockBase:
    if blockTree[2 * node] > 0:
      node = 2 * node
    else:
      node = 2 * node + 1
  let wordIndex = node - blockBase
  return wordIndex * wordBits + countTrailingZeroBits(not presentBits[wordIndex])

let testCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. testCount - 1:
  let targetPosition = nextInt(inputData, scanPos)
  let windowSize = nextInt(inputData, scanPos)
  let periodStart = 2 * windowSize + 1
  let simulationEnd = periodStart + windowSize + 1
  let valueCount = windowSize + 2
  let wordCount = (valueCount + wordBits - 1) div wordBits
  var sequence = newSeq[int](simulationEnd + 1)
  var frequency = newSeq[int](valueCount)
  for position in 0 .. windowSize - 1:
    let knownValue = nextInt(inputData, scanPos)
    sequence[position] = knownValue
    if knownValue <= windowSize:
      frequency[knownValue] += 1
  var blockBase = 1
  while blockBase < wordCount:
    blockBase = blockBase * 2
  var presentBits = newSeq[uint64](wordCount)
  var blockTree = newSeq[int32](2 * blockBase)
  for value in 0 .. valueCount - 1:
    if frequency[value] > 0:
      presentBits[value div wordBits] = presentBits[value div wordBits] or (uint64(1) shl (value mod wordBits))
  for bit in (valueCount - (wordCount - 1) * wordBits) .. wordBits - 1:
    presentBits[wordCount - 1] = presentBits[wordCount - 1] or (uint64(1) shl bit)
  for wordIndex in 0 .. wordCount - 1:
    if presentBits[wordIndex] != allBitsOn:
      blockTree[blockBase + wordIndex] = 1
  for node in countdown(blockBase - 1, 1):
    blockTree[node] = blockTree[2 * node] + blockTree[2 * node + 1]
  var currentMex = firstAbsentValue(presentBits, blockTree, blockBase)
  for position in windowSize .. simulationEnd:
    let generatedValue = currentMex
    sequence[position] = generatedValue
    let expiredValue = sequence[position - windowSize]
    if expiredValue <= windowSize:
      frequency[expiredValue] -= 1
      if frequency[expiredValue] == 0:
        let expiredWord = expiredValue div wordBits
        let wasFull = presentBits[expiredWord] == allBitsOn
        presentBits[expiredWord] = presentBits[expiredWord] and not (uint64(1) shl (expiredValue mod wordBits))
        if wasFull:
          storeWordState(presentBits, blockTree, blockBase, expiredWord)
        if expiredValue < currentMex:
          currentMex = expiredValue
    frequency[generatedValue] = 1
    let generatedWord = generatedValue div wordBits
    presentBits[generatedWord] = presentBits[generatedWord] or (uint64(1) shl (generatedValue mod wordBits))
    if presentBits[generatedWord] == allBitsOn:
      storeWordState(presentBits, blockTree, blockBase, generatedWord)
    if frequency[currentMex] > 0:
      currentMex = firstAbsentValue(presentBits, blockTree, blockBase)
  let targetIndex = targetPosition - 1
  if targetIndex < periodStart:
    appendOutput($sequence[targetIndex])
  else:
    let periodLength = windowSize + 1
    let withinPeriod = (targetIndex - periodStart) mod periodLength
    appendOutput($sequence[periodStart + withinPeriod])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
