{.push checks: off.}
{.passC: "-O3".}
import algorithm

const
  flushBlockBytes = 1 shl 18
  maxNodeCount = 200005
  posBits = 20
  posMask = (1'i64 shl posBits) - 1'i64
  firstDigitValue = 48
  lastDigitValue = 57
  whitespaceLimit = 32
  initialSeed = 2463534242'u32

type
  TreapNode = object
    leftChild: int32
    rightChild: int32
    priority: uint32
    startCard: int32
    cardCount: int32
    subCount: int32

var
  nodes: array[maxNodeCount, TreapNode]
  nodeCount: int32
  rngState: uint32 = initialSeed
  inputData: string
  scanPos: int
  inputLen: int
  packedCards: seq[int64]
  intervalLens: seq[int32]
  intervalRanks: seq[int32]
  fenwickMax: seq[int32]
  traversalStack: seq[int32]

proc nextPriority(): uint32 {.inline.} =
  var state = rngState
  state = state xor (state shl 13)
  state = state xor (state shr 17)
  state = state xor (state shl 5)
  rngState = state
  result = state

proc newNode(startCard, cardCount: int32): int32 {.inline.} =
  inc nodeCount
  result = nodeCount
  nodes[result].leftChild = 0
  nodes[result].rightChild = 0
  nodes[result].priority = nextPriority()
  nodes[result].startCard = startCard
  nodes[result].cardCount = cardCount
  nodes[result].subCount = cardCount

proc pullNode(nodeIdx: int32) {.inline.} =
  let leftIdx = nodes[nodeIdx].leftChild
  let rightIdx = nodes[nodeIdx].rightChild
  var total = nodes[nodeIdx].cardCount
  if leftIdx != 0:
    total += nodes[leftIdx].subCount
  if rightIdx != 0:
    total += nodes[rightIdx].subCount
  nodes[nodeIdx].subCount = total

proc mergeTrees(leftRoot, rightRoot: int32): int32 =
  if leftRoot == 0:
    return rightRoot
  if rightRoot == 0:
    return leftRoot
  if nodes[leftRoot].priority >= nodes[rightRoot].priority:
    nodes[leftRoot].rightChild = mergeTrees(nodes[leftRoot].rightChild, rightRoot)
    pullNode(leftRoot)
    return leftRoot
  else:
    nodes[rightRoot].leftChild = mergeTrees(leftRoot, nodes[rightRoot].leftChild)
    pullNode(rightRoot)
    return rightRoot

proc splitTree(root, prefixCards: int32; leftRoot, rightRoot: var int32) =
  if root == 0:
    leftRoot = 0
    rightRoot = 0
    return
  if prefixCards <= 0:
    leftRoot = 0
    rightRoot = root
    return
  if prefixCards >= nodes[root].subCount:
    leftRoot = root
    rightRoot = 0
    return
  let leftIdx = nodes[root].leftChild
  let leftCards = if leftIdx != 0: nodes[leftIdx].subCount else: 0'i32
  if prefixCards <= leftCards:
    var splitLeft: int32
    splitTree(leftIdx, prefixCards, leftRoot, splitLeft)
    nodes[root].leftChild = splitLeft
    pullNode(root)
    rightRoot = root
  else:
    let currentCards = nodes[root].cardCount
    let remainingAfterLeft = prefixCards - leftCards
    if remainingAfterLeft < currentCards:
      let oldRight = nodes[root].rightChild
      let rightHalfNode = newNode(nodes[root].startCard + remainingAfterLeft, currentCards - remainingAfterLeft)
      nodes[root].cardCount = remainingAfterLeft
      nodes[root].rightChild = 0
      pullNode(root)
      leftRoot = root
      rightRoot = mergeTrees(rightHalfNode, oldRight)
    else:
      var splitRight: int32
      splitTree(nodes[root].rightChild, remainingAfterLeft - currentCards, splitRight, rightRoot)
      nodes[root].rightChild = splitRight
      pullNode(root)
      leftRoot = root

proc readAllInput() =
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  inputLen = inputData.len

proc nextInt(): int32 =
  while scanPos < inputLen and ord(inputData[scanPos]) <= whitespaceLimit:
    inc scanPos
  var isNegative = false
  if scanPos < inputLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < inputLen and inputData[scanPos] == '+':
    inc scanPos
  var parsedValue: int32 = 0
  while scanPos < inputLen:
    let byteVal = ord(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + int32(byteVal - firstDigitValue)
    inc scanPos
  if isNegative: -parsedValue else: parsedValue

proc updateFenwick(startRank, newValue, maxRank: int32) {.inline.} =
  var bitIndex = startRank
  while bitIndex <= maxRank:
    if newValue > fenwickMax[bitIndex]:
      fenwickMax[bitIndex] = newValue
    bitIndex += bitIndex and (-bitIndex)

proc queryFenwick(endRank: int32): int32 {.inline.} =
  var bitIndex = endRank
  var bestValue: int32 = 0
  while bitIndex > 0:
    if fenwickMax[bitIndex] > bestValue:
      bestValue = fenwickMax[bitIndex]
    bitIndex -= bitIndex and (-bitIndex)
  result = bestValue

when isMainModule:
  readAllInput()
  let halfDeck = nextInt()
  let moveCount = nextInt()
  let totalCards = halfDeck * 2
  var root = newNode(1'i32, totalCards)
  for moveIndex in 0 ..< moveCount:
    let moveCommand = nextInt()
    let halfWidth = if moveCommand >= 0: moveCommand else: -moveCommand
    let leftCards = halfDeck - halfWidth
    let middleCards = halfWidth * 2
    var leftTree, restTree, middleTree, rightTree: int32
    splitTree(root, leftCards, leftTree, restTree)
    splitTree(restTree, middleCards, middleTree, rightTree)
    if moveCommand > 0:
      root = mergeTrees(mergeTrees(middleTree, leftTree), rightTree)
    else:
      root = mergeTrees(mergeTrees(leftTree, rightTree), middleTree)
  let totalIntervals = int(nodeCount)
  packedCards.setLen(totalIntervals)
  intervalLens.setLen(totalIntervals)
  intervalRanks.setLen(totalIntervals)
  traversalStack.setLen(totalIntervals + 5)
  var stackTop = 0
  var currentNode = root
  var deckPos = 0
  while currentNode != 0 or stackTop > 0:
    while currentNode != 0:
      traversalStack[stackTop] = currentNode
      inc stackTop
      currentNode = nodes[currentNode].leftChild
    dec stackTop
    let nodeIdx = traversalStack[stackTop]
    packedCards[deckPos] = (int64(nodes[nodeIdx].startCard) shl posBits) or int64(deckPos)
    intervalLens[deckPos] = nodes[nodeIdx].cardCount
    inc deckPos
    currentNode = nodes[nodeIdx].rightChild
  sort(packedCards, cmp[int64])
  for rankIndex in 0 ..< totalIntervals:
    let origPos = int(packedCards[rankIndex] and posMask)
    intervalRanks[origPos] = int32(rankIndex + 1)
  fenwickMax.setLen(totalIntervals + 2)
  let maxRank = int32(totalIntervals)
  var longestKept: int32 = 0
  for intervalIndex in 0 ..< totalIntervals:
    let rankVal = intervalRanks[intervalIndex]
    let candidateLen = queryFenwick(rankVal - 1) + intervalLens[intervalIndex]
    updateFenwick(rankVal, candidateLen, maxRank)
    if candidateLen > longestKept:
      longestKept = candidateLen
  var outputBuffer = ""
  outputBuffer.add $(totalCards - longestKept)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
