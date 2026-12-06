{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const highestValueBit = 46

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

var opKind = newSeq[int]()
var opFirst = newSeq[int]()
var opSecond = newSeq[int]()
var caseStarts = newSeq[int]()
var insertKeys = newSeq[int]()

while true:
  let operationCount = nextInt(inputData, scanPos)
  if operationCount == 0:
    break
  caseStarts.add opKind.len
  for operationIndex in 0 .. operationCount - 1:
    let kind = nextInt(inputData, scanPos)
    let firstValue = nextInt(inputData, scanPos)
    let secondValue = nextInt(inputData, scanPos)
    opKind.add kind
    opFirst.add firstValue
    opSecond.add secondValue
    if kind == 2:
      insertKeys.add firstValue

var keyCount = insertKeys.len
if keyCount > 1:
  var sortGap = 1
  while sortGap < keyCount:
    sortGap = sortGap * 3 + 1
  while sortGap >= 1:
    var outerIndex = sortGap
    while outerIndex < keyCount:
      let carried = insertKeys[outerIndex]
      var innerIndex = outerIndex - sortGap
      while innerIndex >= 0 and insertKeys[innerIndex] > carried:
        insertKeys[innerIndex + sortGap] = insertKeys[innerIndex]
        innerIndex -= sortGap
      insertKeys[innerIndex + sortGap] = carried
      outerIndex += 1
    sortGap = sortGap div 3
var uniqueCount = 0
for keyIndex in 0 .. keyCount - 1:
  if keyIndex == 0 or insertKeys[keyIndex] != insertKeys[keyIndex - 1]:
    insertKeys[uniqueCount] = insertKeys[keyIndex]
    uniqueCount += 1
keyCount = uniqueCount

proc findExact(key: int): int =
  var low = 0
  var high = keyCount - 1
  while low <= high:
    let middle = (low + high) div 2
    if insertKeys[middle] == key:
      return middle
    if insertKeys[middle] < key:
      low = middle + 1
    else:
      high = middle - 1
  return -1

proc lowerBound(key: int): int =
  var low = 0
  var high = keyCount
  while low < high:
    let middle = (low + high) div 2
    if insertKeys[middle] < key:
      low = middle + 1
    else:
      high = middle
  return low

proc upperBound(key: int): int =
  var low = 0
  var high = keyCount
  while low < high:
    let middle = (low + high) div 2
    if insertKeys[middle] <= key:
      low = middle + 1
    else:
      high = middle
  return low

var trieZero = newSeq[int](1)
var trieOne = newSeq[int](1)

proc newNode(): int =
  trieZero.add 0
  trieOne.add 0
  return trieZero.len - 1

proc trieInsert(rootIndex: var int, value: int) =
  if rootIndex == 0:
    rootIndex = newNode()
  var node = rootIndex
  for bit in countdown(highestValueBit, 0):
    let oneBit = (value shr bit) and 1
    if oneBit == 0:
      if trieZero[node] == 0:
        let freshNode = newNode()
        trieZero[node] = freshNode
      node = trieZero[node]
    else:
      if trieOne[node] == 0:
        let freshNode = newNode()
        trieOne[node] = freshNode
      node = trieOne[node]

proc trieMaxXor(rootIndex: int, value: int): int =
  if rootIndex == 0:
    return 0
  var node = rootIndex
  var best = 0
  for bit in countdown(highestValueBit, 0):
    if node == 0:
      break
    let oneBit = (value shr bit) and 1
    let wanted = 1 - oneBit
    if wanted == 0 and trieZero[node] != 0:
      best = best or (1 shl bit)
      node = trieZero[node]
    elif wanted == 1 and trieOne[node] != 0:
      best = best or (1 shl bit)
      node = trieOne[node]
    elif oneBit == 0:
      node = trieZero[node]
    else:
      node = trieOne[node]
  return best

var segmentMax = newSeq[int64](2)
var segmentTag = newSeq[int](2)
var segmentSize = 1
var listRoot = newSeq[int]()
var listPrefix = newSeq[int]()
var listBest = newSeq[int64]()
var listEpoch = newSeq[int]()

proc applyClear(node, tag: int) =
  segmentMax[node] = 0
  if tag > segmentTag[node]:
    segmentTag[node] = tag

proc pushTag(node: int) =
  let tag = segmentTag[node]
  if tag != 0:
    applyClear(node * 2, tag)
    applyClear(node * 2 + 1, tag)
    segmentTag[node] = 0

proc pullMax(node: int) =
  var largest = segmentMax[node * 2]
  if segmentMax[node * 2 + 1] > largest:
    largest = segmentMax[node * 2 + 1]
  segmentMax[node] = largest

proc clearRange(node, leftEdge, rightEdge, queryLeft, queryRight, tag: int) =
  if queryLeft <= leftEdge and rightEdge <= queryRight:
    applyClear(node, tag)
    return
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  if queryLeft <= middle:
    clearRange(node * 2, leftEdge, middle, queryLeft, queryRight, tag)
  if queryRight > middle:
    clearRange(node * 2 + 1, middle + 1, rightEdge, queryLeft, queryRight, tag)
  pullMax(node)

proc appendValue(node, leftEdge, rightEdge, position, value: int) =
  if leftEdge == rightEdge:
    let clearTag = segmentTag[node]
    if clearTag > listEpoch[position]:
      listEpoch[position] = clearTag
      listRoot[position] = 0
      listPrefix[position] = 0
      listBest[position] = 0
    if listRoot[position] == 0:
      listRoot[position] = newNode()
      trieInsert(listRoot[position], 0)
    let newPrefix = listPrefix[position] xor value
    let candidate = trieMaxXor(listRoot[position], newPrefix)
    if int64(candidate) > listBest[position]:
      listBest[position] = int64(candidate)
    trieInsert(listRoot[position], newPrefix)
    listPrefix[position] = newPrefix
    segmentMax[node] = listBest[position]
    return
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  if position <= middle:
    appendValue(node * 2, leftEdge, middle, position, value)
  else:
    appendValue(node * 2 + 1, middle + 1, rightEdge, position, value)
  pullMax(node)

proc queryRange(node, leftEdge, rightEdge, queryLeft, queryRight: int): int64 =
  if queryLeft <= leftEdge and rightEdge <= queryRight:
    return segmentMax[node]
  pushTag(node)
  let middle = (leftEdge + rightEdge) div 2
  var best: int64 = 0
  if queryLeft <= middle:
    best = queryRange(node * 2, leftEdge, middle, queryLeft, queryRight)
  if queryRight > middle:
    let otherValue = queryRange(node * 2 + 1, middle + 1, rightEdge, queryLeft, queryRight)
    if otherValue > best:
      best = otherValue
  return best

proc segmentInit(count: int) =
  segmentSize = 1
  while segmentSize < count:
    segmentSize = segmentSize * 2
  segmentMax = newSeq[int64](2 * segmentSize)
  segmentTag = newSeq[int](2 * segmentSize)
  listRoot = newSeq[int](count)
  listPrefix = newSeq[int](count)
  listBest = newSeq[int64](count)
  listEpoch = newSeq[int](count)

for caseIndex in 0 .. caseStarts.len - 1:
  let caseBegin = caseStarts[caseIndex]
  var caseFinish = opKind.len
  if caseIndex + 1 < caseStarts.len:
    caseFinish = caseStarts[caseIndex + 1]
  segmentInit(keyCount)
  trieZero.setLen(1)
  trieOne.setLen(1)
  for operationIndex in caseBegin .. caseFinish - 1:
    let kind = opKind[operationIndex]
    let firstValue = opFirst[operationIndex]
    let secondValue = opSecond[operationIndex]
    let tag = operationIndex - caseBegin + 1
    if kind == 2:
      let listIndex = findExact(firstValue)
      if listIndex >= 0:
        appendValue(1, 0, segmentSize - 1, listIndex, secondValue)
    elif kind == 1:
      let leftIndex = lowerBound(firstValue)
      let rightIndex = upperBound(secondValue) - 1
      if leftIndex <= rightIndex:
        clearRange(1, 0, segmentSize - 1, leftIndex, rightIndex, tag)
    else:
      let leftIndex = lowerBound(firstValue)
      let rightIndex = upperBound(secondValue) - 1
      var answer: int64 = 0
      if leftIndex <= rightIndex:
        answer = queryRange(1, 0, segmentSize - 1, leftIndex, rightIndex)
      appendOutput($answer)
      outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
