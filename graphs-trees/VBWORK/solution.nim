{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxNodeCount = 100000
const maxFragDim = 200
const maxFragCells = maxFragDim * maxFragDim
const bucketCount = 1 shl 11
const lowBucketMask = 2047'u32
const topBucketMask = 1023'u32
const signOffset = 2147483648'i64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] != '-' and data[pos] != '+' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var isNegative = false
  if pos < data.len and data[pos] == '-':
    isNegative = true
    pos += 1
  elif pos < data.len and data[pos] == '+':
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if isNegative:
    return -value
  return value

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

var nodeKeys: array[maxNodeCount, uint32]
var orderCur: array[maxNodeCount, int32]
var orderNext: array[maxNodeCount, int32]
var radixCounts: array[bucketCount, int32]
var insertOrder: array[maxNodeCount, int32]
var leftChild: array[maxNodeCount, int32]
var rightChild: array[maxNodeCount, int32]
var nodeDepth: array[maxNodeCount, int32]
var workStack: array[maxNodeCount, int32]
var fragGrid: array[maxFragCells, char]

proc radixPass(nodeCount: int, shiftBits: int, bucketMask: uint32, bucketLimit: int, src: var array[maxNodeCount, int32], dst: var array[maxNodeCount, int32]) =
  for bucketIdx in 0..<bucketLimit:
    radixCounts[bucketIdx] = 0
  for idx in 0..<nodeCount:
    let digitVal = int((nodeKeys[int(src[idx])] shr shiftBits) and bucketMask)
    radixCounts[digitVal] += 1
  var runningPos = 0'i32
  for bucketIdx in 0..<bucketLimit:
    let freq = radixCounts[bucketIdx]
    radixCounts[bucketIdx] = runningPos
    runningPos += freq
  for idx in 0..<nodeCount:
    let nodeIdx = src[idx]
    let digitVal = int((nodeKeys[int(nodeIdx)] shr shiftBits) and bucketMask)
    let writePos = int(radixCounts[digitVal])
    radixCounts[digitVal] += 1
    dst[writePos] = nodeIdx

let caseCount = int(nextInt64(inputData, scanPos))
for caseIdx in 0..<caseCount:
  let nodeCount = int(nextInt64(inputData, scanPos))
  for timeIdx in 0..<nodeCount:
    let rawKey = nextInt64(inputData, scanPos)
    nodeKeys[timeIdx] = uint32(rawKey + signOffset)
    orderCur[timeIdx] = int32(timeIdx)

  if nodeCount > 1:
    radixPass(nodeCount, 0, lowBucketMask, bucketCount, orderCur, orderNext)
    radixPass(nodeCount, 11, lowBucketMask, bucketCount, orderNext, orderCur)
    radixPass(nodeCount, 22, topBucketMask, 1024, orderCur, orderNext)
    for rankIdx in 0..<nodeCount:
      insertOrder[rankIdx] = orderNext[rankIdx]
  else:
    insertOrder[0] = 0

  var stackTop = -1
  for rankIdx in 0..<nodeCount:
    leftChild[rankIdx] = -1
    rightChild[rankIdx] = -1
    var lastPopped = -1'i32
    let curTime = insertOrder[rankIdx]
    while stackTop >= 0 and insertOrder[int(workStack[stackTop])] > curTime:
      lastPopped = workStack[stackTop]
      stackTop -= 1
    if stackTop >= 0:
      rightChild[int(workStack[stackTop])] = int32(rankIdx)
    if lastPopped >= 0:
      leftChild[rankIdx] = lastPopped
    stackTop += 1
    workStack[stackTop] = int32(rankIdx)

  let rootRank = int(workStack[0])
  nodeDepth[rootRank] = 0
  workStack[0] = int32(rootRank)
  var dfsTop = 0
  while dfsTop >= 0:
    let curRank = int(workStack[dfsTop])
    dfsTop -= 1
    let nextDepth = nodeDepth[curRank] + 1
    let leftIdx = int(leftChild[curRank])
    if leftIdx >= 0:
      nodeDepth[leftIdx] = nextDepth
      dfsTop += 1
      workStack[dfsTop] = int32(leftIdx)
    let rightIdx = int(rightChild[curRank])
    if rightIdx >= 0:
      nodeDepth[rightIdx] = nextDepth
      dfsTop += 1
      workStack[dfsTop] = int32(rightIdx)

  let fragCount = int(nextInt64(inputData, scanPos))
  appendOutput("Case #")
  appendOutput($(caseIdx + 1))
  outputBuffer.add ':'
  outputBuffer.add '\n'

  for fragIdx in 0..<fragCount:
    let rowStart = nextInt64(inputData, scanPos)
    let colStart = nextInt64(inputData, scanPos)
    let fragRows = int(nextInt64(inputData, scanPos))
    let fragCols = int(nextInt64(inputData, scanPos))
    let rowEnd = rowStart + int64(fragRows) - 1
    let colEnd = colStart + int64(fragCols) - 1
    let totalCells = fragRows * fragCols
    for cellIdx in 0..<totalCells:
      fragGrid[cellIdx] = ' '

    for rankIdx in 0..<nodeCount:
      let nodeRow = int64(nodeDepth[rankIdx]) * 2 + 1
      if nodeRow > rowEnd or nodeRow + 1 < rowStart:
        continue
      let nodeCol = int64(rankIdx) + 1
      let leftIdx = int(leftChild[rankIdx])
      let rightIdx = int(rightChild[rankIdx])
      if nodeRow >= rowStart and nodeRow <= rowEnd:
        let gridRowOffset = int(nodeRow - rowStart) * fragCols
        if nodeCol >= colStart and nodeCol <= colEnd:
          fragGrid[gridRowOffset + int(nodeCol - colStart)] = 'o'
        if leftIdx >= 0:
          let childCol = int64(leftIdx) + 1
          if childCol >= colStart and childCol <= colEnd:
            fragGrid[gridRowOffset + int(childCol - colStart)] = '+'
          let dashLeft = if childCol + 1 > colStart: childCol + 1 else: colStart
          let dashRight = if nodeCol - 1 < colEnd: nodeCol - 1 else: colEnd
          if dashLeft <= dashRight:
            for colPos in int(dashLeft - colStart)..int(dashRight - colStart):
              fragGrid[gridRowOffset + colPos] = '-'
        if rightIdx >= 0:
          let childCol = int64(rightIdx) + 1
          if childCol >= colStart and childCol <= colEnd:
            fragGrid[gridRowOffset + int(childCol - colStart)] = '+'
          let dashLeft = if nodeCol + 1 > colStart: nodeCol + 1 else: colStart
          let dashRight = if childCol - 1 < colEnd: childCol - 1 else: colEnd
          if dashLeft <= dashRight:
            for colPos in int(dashLeft - colStart)..int(dashRight - colStart):
              fragGrid[gridRowOffset + colPos] = '-'
      if nodeRow + 1 >= rowStart and nodeRow + 1 <= rowEnd:
        let pipeRowOffset = int(nodeRow + 1 - rowStart) * fragCols
        if leftIdx >= 0:
          let childCol = int64(leftIdx) + 1
          if childCol >= colStart and childCol <= colEnd:
            fragGrid[pipeRowOffset + int(childCol - colStart)] = '|'
        if rightIdx >= 0:
          let childCol = int64(rightIdx) + 1
          if childCol >= colStart and childCol <= colEnd:
            fragGrid[pipeRowOffset + int(childCol - colStart)] = '|'

    for rowIdx in 0..<fragRows:
      let gridRowOffset = rowIdx * fragCols
      var hasInk = false
      for colIdx in 0..<fragCols:
        if fragGrid[gridRowOffset + colIdx] != ' ':
          hasInk = true
          break
      if hasInk:
        for colIdx in 0..<fragCols:
          outputBuffer.add fragGrid[gridRowOffset + colIdx]
        outputBuffer.add '\n'
        if outputBuffer.len >= flushBlockBytes:
          flushOutput()
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()

flushOutput()
