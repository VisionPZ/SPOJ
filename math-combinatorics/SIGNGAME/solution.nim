{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkSize = 1 shl 18
  WriteChunkSize = 1 shl 18
  MaxTreeSize = 1 shl 17
  MaxNodeCount = MaxTreeSize shl 1

type
  TreeNode = object
    totalSum: int32
    maxPrefix: int32
    maxSuffix: int32
    maxSubarray: int32
    minPrefix: int32
    minSuffix: int32
    minSubarray: int32
    flipFlag: uint8

var
  inputBuffer: array[ReadChunkSize, char]
  inputPos = 0
  inputLen = 0
  outputBuffer: array[WriteChunkSize, char]
  outputPos = 0
  tree: array[MaxNodeCount, TreeNode]
  treeSize = 1
  treeLogSize = 0

proc readNextByte(): char {.inline.} =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuffer[0], ReadChunkSize)
    inputPos = 0
    if inputLen == 0:
      return '\0'
  result = inputBuffer[inputPos]
  inc inputPos

proc readInt32(): int32 {.inline.} =
  var ch = readNextByte()
  while ch != '\0' and ch <= ' ':
    ch = readNextByte()
  var isNegative = false
  if ch == '-':
    isNegative = true
    ch = readNextByte()
  elif ch == '+':
    ch = readNextByte()
  var value: int32 = 0
  while ch >= '0' and ch <= '9':
    value = value * 10'i32 + int32(ord(ch) - ord('0'))
    ch = readNextByte()
  if isNegative:
    return -value
  return value

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeLineInt(value: int32) {.inline.} =
  if outputPos + 16 > WriteChunkSize:
    flushOutput()
  var number = value.int64
  if number < 0:
    outputBuffer[outputPos] = '-'
    inc outputPos
    number = -number
  var digits: array[12, char]
  var digitCount = 0
  if number == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while number > 0:
      digits[digitCount] = chr(ord('0') + int(number mod 10))
      inc digitCount
      number = number div 10
  for i in countdown(digitCount - 1, 0):
    outputBuffer[outputPos] = digits[i]
    inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc flipSelf(nodeIndex: int) {.inline.} =
  let oldMaxPrefix = tree[nodeIndex].maxPrefix
  let oldMaxSuffix = tree[nodeIndex].maxSuffix
  let oldMaxSubarray = tree[nodeIndex].maxSubarray
  tree[nodeIndex].totalSum = -tree[nodeIndex].totalSum
  tree[nodeIndex].maxPrefix = -tree[nodeIndex].minPrefix
  tree[nodeIndex].maxSuffix = -tree[nodeIndex].minSuffix
  tree[nodeIndex].maxSubarray = -tree[nodeIndex].minSubarray
  tree[nodeIndex].minPrefix = -oldMaxPrefix
  tree[nodeIndex].minSuffix = -oldMaxSuffix
  tree[nodeIndex].minSubarray = -oldMaxSubarray

proc flipNode(nodeIndex: int) {.inline.} =
  flipSelf(nodeIndex)
  tree[nodeIndex].flipFlag = tree[nodeIndex].flipFlag xor 1'u8

proc combineNode(parentIndex: int) {.inline.} =
  let leftIndex = parentIndex shl 1
  let rightIndex = leftIndex or 1
  let leftSum = tree[leftIndex].totalSum
  let rightSum = tree[rightIndex].totalSum
  let leftMaxPrefix = tree[leftIndex].maxPrefix
  let rightMaxPrefix = tree[rightIndex].maxPrefix
  let leftMaxSuffix = tree[leftIndex].maxSuffix
  let rightMaxSuffix = tree[rightIndex].maxSuffix
  let leftMinPrefix = tree[leftIndex].minPrefix
  let rightMinPrefix = tree[rightIndex].minPrefix
  let leftMinSuffix = tree[leftIndex].minSuffix
  let rightMinSuffix = tree[rightIndex].minSuffix

  tree[parentIndex].totalSum = leftSum + rightSum
  tree[parentIndex].maxPrefix = max(leftMaxPrefix, leftSum + rightMaxPrefix)
  tree[parentIndex].maxSuffix = max(rightMaxSuffix, rightSum + leftMaxSuffix)
  tree[parentIndex].maxSubarray = max(
    max(tree[leftIndex].maxSubarray, tree[rightIndex].maxSubarray),
    leftMaxSuffix + rightMaxPrefix
  )
  tree[parentIndex].minPrefix = min(leftMinPrefix, leftSum + rightMinPrefix)
  tree[parentIndex].minSuffix = min(rightMinSuffix, rightSum + leftMinSuffix)
  tree[parentIndex].minSubarray = min(
    min(tree[leftIndex].minSubarray, tree[rightIndex].minSubarray),
    leftMinSuffix + rightMinPrefix
  )

proc pushAncestors(leafIndex: int) {.inline.} =
  for shift in countdown(treeLogSize, 1):
    let ancestor = leafIndex shr shift
    if tree[ancestor].flipFlag != 0'u8:
      let leftChild = ancestor shl 1
      flipNode(leftChild)
      flipNode(leftChild or 1)
      tree[ancestor].flipFlag = 0'u8

proc pullAncestors(leafIndex: int) {.inline.} =
  var current = leafIndex shr 1
  while current > 0:
    combineNode(current)
    if tree[current].flipFlag != 0'u8:
      flipSelf(current)
    current = current shr 1

proc rangeFlip(leftPos, rightPos: int) {.inline.} =
  let leftStart = leftPos + treeSize
  let rightStart = rightPos + treeSize
  var leftIndex = leftStart
  var rightIndex = rightStart
  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      flipNode(leftIndex)
      inc leftIndex
    if (rightIndex and 1) == 0:
      flipNode(rightIndex)
      dec rightIndex
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  pullAncestors(leftStart)
  if rightStart != leftStart:
    pullAncestors(rightStart)

proc rangeQuery(leftPos, rightPos: int): int32 {.inline.} =
  var leftIndex = leftPos + treeSize
  var rightIndex = rightPos + treeSize
  pushAncestors(leftIndex)
  if rightIndex != leftIndex:
    pushAncestors(rightIndex)

  var hasLeft = false
  var hasRight = false
  var leftTotal: int32 = 0
  var leftMaxPref: int32 = 0
  var leftMaxSuf: int32 = 0
  var leftMaxSub: int32 = 0
  var rightTotal: int32 = 0
  var rightMaxPref: int32 = 0
  var rightMaxSuf: int32 = 0
  var rightMaxSub: int32 = 0

  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      let curTotal = tree[leftIndex].totalSum
      let curMaxPref = tree[leftIndex].maxPrefix
      let curMaxSuf = tree[leftIndex].maxSuffix
      let curMaxSub = tree[leftIndex].maxSubarray
      if not hasLeft:
        hasLeft = true
        leftTotal = curTotal
        leftMaxPref = curMaxPref
        leftMaxSuf = curMaxSuf
        leftMaxSub = curMaxSub
      else:
        leftMaxSub = max(max(leftMaxSub, curMaxSub), leftMaxSuf + curMaxPref)
        leftMaxPref = max(leftMaxPref, leftTotal + curMaxPref)
        leftMaxSuf = max(curMaxSuf, curTotal + leftMaxSuf)
        leftTotal = leftTotal + curTotal
      inc leftIndex
    if (rightIndex and 1) == 0:
      let curTotal = tree[rightIndex].totalSum
      let curMaxPref = tree[rightIndex].maxPrefix
      let curMaxSuf = tree[rightIndex].maxSuffix
      let curMaxSub = tree[rightIndex].maxSubarray
      if not hasRight:
        hasRight = true
        rightTotal = curTotal
        rightMaxPref = curMaxPref
        rightMaxSuf = curMaxSuf
        rightMaxSub = curMaxSub
      else:
        rightMaxSub = max(max(curMaxSub, rightMaxSub), curMaxSuf + rightMaxPref)
        rightMaxPref = max(curMaxPref, curTotal + rightMaxPref)
        rightMaxSuf = max(rightMaxSuf, rightTotal + curMaxSuf)
        rightTotal = curTotal + rightTotal
      dec rightIndex
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1

  if not hasLeft:
    return rightMaxSub
  if not hasRight:
    return leftMaxSub
  return max(max(leftMaxSub, rightMaxSub), leftMaxSuf + rightMaxPref)

proc main() =
  let caseCount = int(readInt32())
  for caseIndex in 0 ..< caseCount:
    let ballCount = int(readInt32())
    treeSize = 1
    treeLogSize = 0
    while treeSize < ballCount:
      treeSize = treeSize shl 1
      inc treeLogSize

    for i in 0 ..< ballCount:
      let mass = readInt32()
      let leafIndex = treeSize + i
      tree[leafIndex].totalSum = mass
      tree[leafIndex].maxPrefix = mass
      tree[leafIndex].maxSuffix = mass
      tree[leafIndex].maxSubarray = mass
      tree[leafIndex].minPrefix = mass
      tree[leafIndex].minSuffix = mass
      tree[leafIndex].minSubarray = mass
      tree[leafIndex].flipFlag = 0'u8

    for i in ballCount ..< treeSize:
      let leafIndex = treeSize + i
      tree[leafIndex].totalSum = 0'i32
      tree[leafIndex].maxPrefix = 0'i32
      tree[leafIndex].maxSuffix = 0'i32
      tree[leafIndex].maxSubarray = 0'i32
      tree[leafIndex].minPrefix = 0'i32
      tree[leafIndex].minSuffix = 0'i32
      tree[leafIndex].minSubarray = 0'i32
      tree[leafIndex].flipFlag = 0'u8

    for i in countdown(treeSize - 1, 1):
      combineNode(i)
      tree[i].flipFlag = 0'u8

    let queryCount = int(readInt32())
    for i in 0 ..< queryCount:
      let opKind = readInt32()
      let leftBound = int(readInt32())
      let rightBound = int(readInt32())
      if opKind == 0'i32:
        rangeFlip(leftBound, rightBound)
      else:
        writeLineInt(rangeQuery(leftBound, rightBound))

  flushOutput()

main()
