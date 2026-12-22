{.push checks: off.}
{.passC: "-O3".}
import algorithm

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 18
const firstDigitValue = 48
const coordOffset = 200_000_000'i64
const enterRankBase = 300_000_000'i64
const maxSideSentinel = 200_000_000'i32
const eventKeyShift = 29

type SweepEvent = object
  sortKey: int64
  taggedId: int32

var inputData = ""
var readChunk = newString(readChunkBytes)
while true:
  let gotBytes = stdin.readBuffer(addr readChunk[0], readChunkBytes)
  if gotBytes <= 0:
    break
  let prevLen = inputData.len
  inputData.setLen(prevLen + gotBytes)
  copyMem(addr inputData[prevLen], addr readChunk[0], gotBytes)

var scanPos = 0

proc nextInt(): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let curChar = inputData[scanPos]
    if (curChar >= '0' and curChar <= '9') or curChar == '-':
      break
    inc scanPos
  var isNegative = false
  if scanPos < totalLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    int32(-value)
  else:
    int32(value)

proc compareEvents(leftEvent, rightEvent: SweepEvent): int =
  if leftEvent.sortKey < rightEvent.sortKey:
    -1
  elif leftEvent.sortKey > rightEvent.sortKey:
    1
  else:
    0

var sortedY: seq[int32] = @[]

proc lowerBoundY(target: int32, count: int): int =
  var lowIdx = 0
  var highIdx = count
  while lowIdx < highIdx:
    let midIdx = (lowIdx + highIdx) shr 1
    if sortedY[midIdx] < target:
      lowIdx = midIdx + 1
    else:
      highIdx = midIdx
  lowIdx

var squareBottomY: seq[int32] = @[]
var squareSide: seq[int32] = @[]
var compLow: seq[int32] = @[]
var compHigh: seq[int32] = @[]
var events: seq[SweepEvent] = @[]
var segHead: seq[int32] = @[]
var poolSquare: seq[int32] = @[]
var poolPrev: seq[int32] = @[]
var parentId: seq[int32] = @[]
var firstChild: seq[int32] = @[]
var nextSibling: seq[int32] = @[]
var traversalOrder: seq[int32] = @[]
var grundy: seq[int32] = @[]
var neededGrundy: seq[int32] = @[]

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = int(nextInt())
for caseIdx in 0 ..< caseCount:
  let squareCount = int(nextInt())
  let sizeWithSentinel = squareCount + 1
  squareBottomY.setLen(sizeWithSentinel)
  squareSide.setLen(sizeWithSentinel)
  compLow.setLen(sizeWithSentinel)
  compHigh.setLen(sizeWithSentinel)
  parentId.setLen(sizeWithSentinel)
  firstChild.setLen(sizeWithSentinel)
  nextSibling.setLen(sizeWithSentinel)
  grundy.setLen(sizeWithSentinel)
  neededGrundy.setLen(sizeWithSentinel)
  traversalOrder.setLen(squareCount)
  sortedY.setLen(squareCount)
  events.setLen(squareCount shl 1)

  for squareIdx in 1..squareCount:
    let leftX = nextInt()
    let bottomY = nextInt()
    let sideLen = nextInt()
    squareBottomY[squareIdx] = bottomY
    squareSide[squareIdx] = sideLen
    sortedY[squareIdx - 1] = bottomY
    let enterX = coordOffset + int64(leftX)
    let exitX = coordOffset + int64(leftX + sideLen)
    let enterRank = enterRankBase - int64(sideLen)
    let exitRank = int64(sideLen)
    let eventPos = (squareIdx - 1) shl 1
    events[eventPos] = SweepEvent(
      sortKey: (enterX shl eventKeyShift) or enterRank,
      taggedId: int32(squareIdx)
    )
    events[eventPos + 1] = SweepEvent(
      sortKey: (exitX shl eventKeyShift) or exitRank,
      taggedId: int32(-squareIdx)
    )

  sort(sortedY, cmp[int32])
  var uniqueCount = 0
  for i in 0 ..< squareCount:
    if i == 0 or sortedY[i] != sortedY[i - 1]:
      sortedY[uniqueCount] = sortedY[i]
      inc uniqueCount

  for squareIdx in 1..squareCount:
    let bottomY = squareBottomY[squareIdx]
    compLow[squareIdx] = int32(lowerBoundY(bottomY, uniqueCount))
    compHigh[squareIdx] = int32(lowerBoundY(bottomY + squareSide[squareIdx], uniqueCount))

  sort(events, compareEvents)

  var treeSize = 1
  while treeSize < uniqueCount:
    treeSize = treeSize shl 1
  let totalTreeNodes = treeSize shl 1
  segHead.setLen(totalTreeNodes)
  for i in 0 ..< totalTreeNodes:
    segHead[i] = 0

  let maxPoolSize = squareCount * 32 + 4
  if poolSquare.len < maxPoolSize:
    poolSquare.setLen(maxPoolSize)
    poolPrev.setLen(maxPoolSize)
  var poolTop: int32 = 1

  for eventIdx in 0 ..< events.len:
    let tagged = events[eventIdx].taggedId
    if tagged > 0:
      let squareIdx = int(tagged)
      let lowIdx = int(compLow[squareIdx])
      var bestParent: int32 = 0
      var bestSide: int32 = maxSideSentinel
      var treeNode = treeSize + lowIdx
      while treeNode > 0:
        let headIdx = segHead[treeNode]
        if headIdx != 0:
          let candId = poolSquare[headIdx]
          let candSide = squareSide[candId]
          if candSide < bestSide:
            bestSide = candSide
            bestParent = candId
        treeNode = treeNode shr 1
      parentId[squareIdx] = bestParent

      var leftNode = treeSize + lowIdx
      var rightNode = treeSize + int(compHigh[squareIdx])
      while leftNode < rightNode:
        if (leftNode and 1) != 0:
          poolSquare[poolTop] = tagged
          poolPrev[poolTop] = segHead[leftNode]
          segHead[leftNode] = poolTop
          inc poolTop
          inc leftNode
        if (rightNode and 1) != 0:
          dec rightNode
          poolSquare[poolTop] = tagged
          poolPrev[poolTop] = segHead[rightNode]
          segHead[rightNode] = poolTop
          inc poolTop
        leftNode = leftNode shr 1
        rightNode = rightNode shr 1
    else:
      let squareIdx = int(-tagged)
      var leftNode = treeSize + int(compLow[squareIdx])
      var rightNode = treeSize + int(compHigh[squareIdx])
      while leftNode < rightNode:
        if (leftNode and 1) != 0:
          segHead[leftNode] = poolPrev[segHead[leftNode]]
          inc leftNode
        if (rightNode and 1) != 0:
          dec rightNode
          segHead[rightNode] = poolPrev[segHead[rightNode]]
        leftNode = leftNode shr 1
        rightNode = rightNode shr 1

  for i in 0..squareCount:
    firstChild[i] = 0
  for squareIdx in 1..squareCount:
    let parentNode = int(parentId[squareIdx])
    nextSibling[squareIdx] = firstChild[parentNode]
    firstChild[parentNode] = int32(squareIdx)

  var orderLen = 0
  var rootId = firstChild[0]
  while rootId != 0:
    traversalOrder[orderLen] = rootId
    inc orderLen
    rootId = nextSibling[rootId]

  var readIdx = 0
  while readIdx < orderLen:
    let currId = int(traversalOrder[readIdx])
    inc readIdx
    var childId = firstChild[currId]
    while childId != 0:
      traversalOrder[orderLen] = childId
      inc orderLen
      childId = nextSibling[childId]

  for i in countdown(orderLen - 1, 0):
    let currId = int(traversalOrder[i])
    var childXor: int32 = 0
    var childId = firstChild[currId]
    while childId != 0:
      childXor = childXor xor grundy[childId]
      childId = nextSibling[childId]
    grundy[currId] = childXor + 1

  var totalXor: int32 = 0
  rootId = firstChild[0]
  while rootId != 0:
    totalXor = totalXor xor grundy[rootId]
    rootId = nextSibling[rootId]

  if totalXor == 0:
    outputBuffer.add "Fit\n"
  else:
    for i in 1..squareCount:
      neededGrundy[i] = -1
    rootId = firstChild[0]
    while rootId != 0:
      neededGrundy[rootId] = grundy[rootId] xor totalXor
      rootId = nextSibling[rootId]
    var bestMove: int32 = int32(squareCount + 1)
    for i in 0 ..< orderLen:
      let currId = int(traversalOrder[i])
      let target = neededGrundy[currId]
      if target <= 0:
        if target == 0 and int32(currId) < bestMove:
          bestMove = int32(currId)
      else:
        let xorDelta = (grundy[currId] - 1) xor (target - 1)
        var childId = firstChild[currId]
        while childId != 0:
          neededGrundy[childId] = grundy[childId] xor xorDelta
          childId = nextSibling[childId]
    outputBuffer.add "Fat "
    outputBuffer.add $bestMove
    outputBuffer.add '\n'

  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

flushOutput()
