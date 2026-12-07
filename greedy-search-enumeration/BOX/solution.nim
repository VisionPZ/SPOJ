{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const digitSlots = 24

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = newString(flushBlockBytes)
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendInteger(value: int64) =
  if outputLength > flushBlockBytes - digitSlots:
    flushOutput()
  if value == 0:
    outputBuffer[outputLength] = '0'
    outputLength += 1
    return
  var digits: array[digitSlots, char]
  var count = 0
  var remaining = value
  while remaining > 0:
    digits[count] = char(firstDigitValue + int(remaining mod 10))
    remaining = remaining div 10
    count += 1
  while count > 0:
    count -= 1
    outputBuffer[outputLength] = digits[count]
    outputLength += 1

proc appendNewline() =
  if outputLength >= flushBlockBytes:
    flushOutput()
  outputBuffer[outputLength] = '\n'
  outputLength += 1

var heapValue: seq[int]
var heapLeft: seq[int]
var heapRight: seq[int]
var heapLazy: seq[int]
var mergeStack: seq[int]

var clusterLeft: seq[int]
var clusterRight: seq[int]
var clusterLeftSize: seq[int]
var clusterRightSize: seq[int]
var clusterLeftSum: seq[int64]
var clusterRightSum: seq[int64]
var dequeHead = 0
var dequeCount = 0
var dequeCapacity = 0

proc dequeIndex(position: int): int =
  var index = dequeHead + position
  if index >= dequeCapacity:
    index -= dequeCapacity
  return index

proc pushLazy(node: int) =
  let add = heapLazy[node]
  if add != 0:
    let leftChild = heapLeft[node]
    if leftChild >= 0:
      heapValue[leftChild] += add
      heapLazy[leftChild] += add
    let rightChild = heapRight[node]
    if rightChild >= 0:
      heapValue[rightChild] += add
      heapLazy[rightChild] += add
    heapLazy[node] = 0

proc mergeHeaps(firstRoot: int, secondRoot: int, wantMax: bool): int =
  if firstRoot < 0:
    return secondRoot
  if secondRoot < 0:
    return firstRoot
  var leftRoot = firstRoot
  var rightRoot = secondRoot
  var stackTop = 0
  while leftRoot >= 0 and rightRoot >= 0:
    pushLazy(leftRoot)
    pushLazy(rightRoot)
    if (wantMax and heapValue[leftRoot] < heapValue[rightRoot]) or
       ((not wantMax) and heapValue[leftRoot] > heapValue[rightRoot]):
      let swapRoot = leftRoot
      leftRoot = rightRoot
      rightRoot = swapRoot
    let swapChild = heapLeft[leftRoot]
    heapLeft[leftRoot] = heapRight[leftRoot]
    heapRight[leftRoot] = swapChild
    mergeStack[stackTop] = leftRoot
    stackTop += 1
    leftRoot = heapLeft[leftRoot]
  var baseRoot = leftRoot
  if baseRoot < 0:
    baseRoot = rightRoot
  while stackTop > 0:
    stackTop -= 1
    let node = mergeStack[stackTop]
    heapLeft[node] = baseRoot
    baseRoot = node
  return baseRoot

proc detachRoot(node: int, wantMax: bool): int =
  pushLazy(node)
  result = mergeHeaps(heapLeft[node], heapRight[node], wantMax)
  heapLeft[node] = -1
  heapRight[node] = -1
  heapLazy[node] = 0

proc mergeClusterPair(leftIndex: int, rightIndex: int) =
  var leftRoot = mergeHeaps(clusterLeft[leftIndex], clusterLeft[rightIndex], true)
  var rightRoot = mergeHeaps(clusterRight[leftIndex], clusterRight[rightIndex], false)
  var leftSize = clusterLeftSize[leftIndex] + clusterLeftSize[rightIndex]
  var rightSize = clusterRightSize[leftIndex] + clusterRightSize[rightIndex]
  var leftSum = clusterLeftSum[leftIndex] + clusterLeftSum[rightIndex]
  var rightSum = clusterRightSum[leftIndex] + clusterRightSum[rightIndex]
  let wantedLeftSize = (leftSize + rightSize) div 2
  while leftSize > wantedLeftSize:
    let node = leftRoot
    leftRoot = detachRoot(node, true)
    rightRoot = mergeHeaps(rightRoot, node, false)
    leftSize -= 1
    rightSize += 1
    leftSum -= int64(heapValue[node])
    rightSum += int64(heapValue[node])
  while leftSize < wantedLeftSize:
    let node = rightRoot
    rightRoot = detachRoot(node, false)
    leftRoot = mergeHeaps(leftRoot, node, true)
    rightSize -= 1
    leftSize += 1
    rightSum -= int64(heapValue[node])
    leftSum += int64(heapValue[node])
  while leftSize > 0 and rightSize > 0 and heapValue[leftRoot] > heapValue[rightRoot]:
    let maxNode = leftRoot
    leftRoot = detachRoot(maxNode, true)
    let minNode = rightRoot
    rightRoot = detachRoot(minNode, false)
    leftRoot = mergeHeaps(leftRoot, minNode, true)
    rightRoot = mergeHeaps(rightRoot, maxNode, false)
    leftSum += int64(heapValue[minNode]) - int64(heapValue[maxNode])
    rightSum += int64(heapValue[maxNode]) - int64(heapValue[minNode])
  clusterLeft[leftIndex] = leftRoot
  clusterRight[leftIndex] = rightRoot
  clusterLeftSize[leftIndex] = leftSize
  clusterRightSize[leftIndex] = rightSize
  clusterLeftSum[leftIndex] = leftSum
  clusterRightSum[leftIndex] = rightSum

proc solveGeneral(counts: seq[int], boxCount: int, ballTotal: int): int64 =
  let shift = boxCount - ballTotal
  let capacity = ballTotal + 2
  heapValue.setLen(capacity)
  heapLeft.setLen(capacity)
  heapRight.setLen(capacity)
  heapLazy.setLen(capacity)
  mergeStack.setLen(capacity)
  clusterLeft.setLen(capacity)
  clusterRight.setLen(capacity)
  clusterLeftSize.setLen(capacity)
  clusterRightSize.setLen(capacity)
  clusterLeftSum.setLen(capacity)
  clusterRightSum.setLen(capacity)
  dequeCapacity = capacity
  dequeHead = 0
  dequeCount = 0
  var nodeCount = 0
  var ballIndex = 0
  for boxIndex in 0 .. boxCount - 1:
    let ballCount = counts[boxIndex]
    for ballOffset in 0 .. ballCount - 1:
      let value = boxIndex - ballIndex
      heapValue[nodeCount] = value
      heapLeft[nodeCount] = -1
      heapRight[nodeCount] = -1
      heapLazy[nodeCount] = 0
      let backIndex = dequeIndex(dequeCount)
      clusterLeft[backIndex] = -1
      clusterRight[backIndex] = nodeCount
      clusterLeftSize[backIndex] = 0
      clusterRightSize[backIndex] = 1
      clusterLeftSum[backIndex] = 0
      clusterRightSum[backIndex] = int64(value)
      nodeCount += 1
      dequeCount += 1
      ballIndex += 1
      while dequeCount >= 2:
        let leftIndex = dequeIndex(dequeCount - 2)
        let rightIndex = dequeIndex(dequeCount - 1)
        if heapValue[clusterRight[leftIndex]] <= heapValue[clusterRight[rightIndex]]:
          break
        mergeClusterPair(leftIndex, rightIndex)
        dequeCount -= 1
  while dequeCount >= 2:
    let frontIndex = dequeHead
    let backIndex = dequeIndex(dequeCount - 1)
    if heapValue[clusterRight[backIndex]] - heapValue[clusterRight[frontIndex]] <= shift:
      break
    var frontLeftRoot = clusterLeft[frontIndex]
    let frontRightRoot = clusterRight[frontIndex]
    let frontLeftSize = clusterLeftSize[frontIndex]
    let frontRightSize = clusterRightSize[frontIndex]
    if frontLeftRoot >= 0:
      heapValue[frontLeftRoot] += shift
      heapLazy[frontLeftRoot] += shift
    heapValue[frontRightRoot] += shift
    heapLazy[frontRightRoot] += shift
    clusterLeftSum[frontIndex] = clusterLeftSum[frontIndex] +
      int64(shift) * int64(frontLeftSize)
    clusterRightSum[frontIndex] = clusterRightSum[frontIndex] +
      int64(shift) * int64(frontRightSize)
    dequeHead += 1
    if dequeHead >= dequeCapacity:
      dequeHead -= dequeCapacity
    dequeCount -= 2
    mergeClusterPair(backIndex, frontIndex)
    dequeCount += 1
    while dequeCount >= 2:
      let leftIndex = dequeIndex(dequeCount - 2)
      let rightIndex = dequeIndex(dequeCount - 1)
      if heapValue[clusterRight[leftIndex]] <= heapValue[clusterRight[rightIndex]]:
        break
      mergeClusterPair(leftIndex, rightIndex)
      dequeCount -= 1
  var totalCost: int64 = 0
  for position in 0 .. dequeCount - 1:
    let index = dequeIndex(position)
    let median = heapValue[clusterRight[index]]
    totalCost += int64(median) * int64(clusterLeftSize[index]) -
      clusterLeftSum[index] + clusterRightSum[index] -
      int64(median) * int64(clusterRightSize[index])
  return totalCost

proc solveFullCircle(counts: seq[int], boxCount: int, ballTotal: int): int64 =
  var ballValues = newSeq[int](ballTotal)
  var ballIndex = 0
  for boxIndex in 0 .. boxCount - 1:
    let ballCount = counts[boxIndex]
    for ballOffset in 0 .. ballCount - 1:
      ballValues[ballIndex] = boxIndex - ballIndex
      ballIndex += 1
  sort(ballValues, proc (firstValue, secondValue: int): int = cmp(firstValue, secondValue))
  let median = ballValues[ballTotal div 2]
  var totalCost: int64 = 0
  for value in ballValues:
    totalCost += abs(int64(value) - int64(median))
  return totalCost

let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let boxCount = nextInt(inputData, scanPos)
  var counts = newSeq[int](boxCount)
  var ballTotal = 0
  for boxIndex in 0 .. boxCount - 1:
    let ballCount = nextInt(inputData, scanPos)
    counts[boxIndex] = ballCount
    ballTotal += ballCount
  var answer: int64 = 0
  if ballTotal == 0:
    answer = 0
  elif ballTotal == boxCount:
    answer = solveFullCircle(counts, boxCount, ballTotal)
  else:
    answer = solveGeneral(counts, boxCount, ballTotal)
  appendInteger(answer)
  appendNewline()

flushOutput()
