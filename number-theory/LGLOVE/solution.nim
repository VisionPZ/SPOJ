{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const answerModulus = 1000000007
const valueLimit = 300000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'-', '0'..'9'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  sign * value

var smallestPrime = newSeq[int](valueLimit + 1)
for candidate in 2..valueLimit:
  if smallestPrime[candidate] == 0:
    var multiple = candidate
    while multiple <= valueLimit:
      if smallestPrime[multiple] == 0:
        smallestPrime[multiple] = candidate
      multiple += candidate

var lcmTable = newSeq[int](valueLimit + 1)
lcmTable[1] = 1
for value in 2..valueLimit:
  var entry = lcmTable[value - 1]
  let basePrime = smallestPrime[value]
  var remainder = value
  while remainder mod basePrime == 0:
    remainder = remainder div basePrime
  if remainder == 1:
    entry = (entry * basePrime) mod answerModulus
  lcmTable[value] = entry

let elementCount = nextInt()
let queryCount = nextInt()

let treeSize = 4 * elementCount + 8
var treeMin = newSeq[int](treeSize)
var treeMax = newSeq[int](treeSize)
var treeLazy = newSeq[int](treeSize)
var initialValues = newSeq[int](elementCount)
for index in 0..<elementCount:
  initialValues[index] = nextInt()

proc pull(node: int) =
  let left = node * 2
  let right = node * 2 + 1
  treeMax[node] = max(treeMax[left], treeMax[right])
  treeMin[node] = min(treeMin[left], treeMin[right])

proc build(node, left, right: int) =
  if left == right:
    treeMin[node] = initialValues[left]
    treeMax[node] = initialValues[left]
  else:
    let middle = (left + right) div 2
    build(node * 2, left, middle)
    build(node * 2 + 1, middle + 1, right)
    pull(node)

proc applyDelta(node, delta: int) =
  treeMin[node] += delta
  treeMax[node] += delta
  treeLazy[node] += delta

proc push(node: int) =
  if treeLazy[node] != 0:
    applyDelta(node * 2, treeLazy[node])
    applyDelta(node * 2 + 1, treeLazy[node])
    treeLazy[node] = 0

proc update(node, left, right, queryLeft, queryRight, delta: int) =
  if queryLeft <= left and right <= queryRight:
    applyDelta(node, delta)
    return
  push(node)
  let middle = (left + right) div 2
  if queryLeft <= middle:
    update(node * 2, left, middle, queryLeft, queryRight, delta)
  if queryRight > middle:
    update(node * 2 + 1, middle + 1, right, queryLeft, queryRight, delta)
  pull(node)

proc query(node, left, right, queryLeft, queryRight: int): (int, int) =
  if queryLeft <= left and right <= queryRight:
    return (treeMin[node], treeMax[node])
  push(node)
  let middle = (left + right) div 2
  if queryRight <= middle:
    return query(node * 2, left, middle, queryLeft, queryRight)
  if queryLeft > middle:
    return query(node * 2 + 1, middle + 1, right, queryLeft, queryRight)
  let leftPart = query(node * 2, left, middle, queryLeft, queryRight)
  let rightPart = query(node * 2 + 1, middle + 1, right, queryLeft, queryRight)
  (min(leftPart[0], rightPart[0]), max(leftPart[1], rightPart[1]))

var outputBuffer = ""

proc appendAnswer(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

build(1, 0, elementCount - 1)

for _ in 0..<queryCount:
  let kind = nextInt()
  let leftIndex = nextInt()
  let rightIndex = nextInt()
  if kind == 0:
    let delta = nextInt()
    update(1, 0, elementCount - 1, leftIndex, rightIndex, delta)
  else:
    let summary = query(1, 0, elementCount - 1, leftIndex, rightIndex)
    if kind == 1:
      appendAnswer(lcmTable[summary[1]])
    else:
      appendAnswer(lcmTable[summary[0]])

stdout.write outputBuffer
outputBuffer.setLen 0
