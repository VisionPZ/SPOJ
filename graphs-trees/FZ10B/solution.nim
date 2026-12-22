{.push checks: off.}
{.passC: "-O3".}

const
  maxNodes = 300
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  infinityCap = 1'i64 shl 62

var
  adjacency: array[maxNodes, array[maxNodes, int64]]
  activeNodes: array[maxNodes, int32]
  posInActive: array[maxNodes, int32]
  remainingNodes: array[maxNodes, int32]
  visitOrder: array[maxNodes, int32]
  keyValues: array[maxNodes, int64]
  keyHistory: array[maxNodes, int64]
  isQueued: array[maxNodes, bool]
  parentNode: array[maxNodes, int32]
  mergeLeft: array[maxNodes, int32]
  mergeRight: array[maxNodes, int32]
  outputBuffer: string
  inputData: string
  scanPos: int

proc readAllInput() =
  var capacity = readChunkBytes
  inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if capacity - totalBytes < readChunkBytes:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)

proc nextInt(): int =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  parsedValue

proc findRoot(node: int32): int32 =
  var currentNode = node
  while parentNode[currentNode] != currentNode:
    currentNode = parentNode[currentNode]
  var fixNode = node
  while parentNode[fixNode] != currentNode:
    let nextParent = parentNode[fixNode]
    parentNode[fixNode] = currentNode
    fixNode = nextParent
  currentNode

proc mergePair(leftNode, rightNode: int32, activeCount: var int) =
  let keepRoot = findRoot(leftNode)
  let dropRoot = findRoot(rightNode)
  if keepRoot == dropRoot:
    return
  parentNode[dropRoot] = keepRoot
  let dropPos = posInActive[dropRoot]
  dec activeCount
  let tailNode = activeNodes[activeCount]
  activeNodes[dropPos] = tailNode
  posInActive[tailNode] = dropPos
  for i in 0..<activeCount:
    let otherNode = activeNodes[i]
    if otherNode != keepRoot:
      let mergedWeight = adjacency[keepRoot][otherNode] + adjacency[dropRoot][otherNode]
      adjacency[keepRoot][otherNode] = mergedWeight
      adjacency[otherNode][keepRoot] = mergedWeight

proc globalMinCut(nodeCount: int): int64 =
  var activeCount = nodeCount
  var bestCut = infinityCap
  for i in 0..<nodeCount:
    activeNodes[i] = int32(i)
    posInActive[i] = int32(i)
    parentNode[i] = int32(i)
    var rowSum: int64 = 0
    for j in 0..<nodeCount:
      rowSum += adjacency[i][j]
    if rowSum < bestCut:
      bestCut = rowSum
  if bestCut == 0:
    return 0
  while activeCount > 1:
    for i in 0..<activeCount:
      let node = activeNodes[i]
      keyValues[node] = 0
      isQueued[node] = false
      remainingNodes[i] = node
    var remainingCount = activeCount
    var mergeCount = 0
    for step in 0..<activeCount:
      var chosenPos = 0
      var bestKey = keyValues[remainingNodes[0]]
      for i in 1..<remainingCount:
        let candidateKey = keyValues[remainingNodes[i]]
        if candidateKey > bestKey:
          bestKey = candidateKey
          chosenPos = i
      let chosenNode = remainingNodes[chosenPos]
      dec remainingCount
      remainingNodes[chosenPos] = remainingNodes[remainingCount]
      visitOrder[step] = chosenNode
      keyHistory[step] = bestKey
      for i in 0..<remainingCount:
        let otherNode = remainingNodes[i]
        let edgeWeight = adjacency[chosenNode][otherNode]
        if edgeWeight > 0:
          let nextKey = keyValues[otherNode] + edgeWeight
          keyValues[otherNode] = nextKey
          if nextKey >= bestCut and not isQueued[otherNode]:
            isQueued[otherNode] = true
            mergeLeft[mergeCount] = chosenNode
            mergeRight[mergeCount] = otherNode
            inc mergeCount
    let lastKey = keyHistory[activeCount - 1]
    if lastKey < bestCut:
      bestCut = lastKey
      if bestCut == 0:
        return 0
    let previousCount = activeCount
    mergePair(visitOrder[previousCount - 2], visitOrder[previousCount - 1], activeCount)
    for step in 1..<(previousCount - 1):
      if activeCount == 1:
        break
      if keyHistory[step] >= bestCut:
        mergePair(visitOrder[step - 1], visitOrder[step], activeCount)
    for i in 0..<mergeCount:
      if activeCount == 1:
        break
      mergePair(mergeLeft[i], mergeRight[i], activeCount)
  bestCut

proc main() =
  readAllInput()
  while true:
    let nodeCount = nextInt()
    let edgeCount = nextInt()
    let entranceNode = nextInt()
    if nodeCount == 0 and edgeCount == 0 and entranceNode == 0:
      break
    for i in 0..<nodeCount:
      for j in 0..<nodeCount:
        adjacency[i][j] = 0
    for i in 0..<edgeCount:
      let leftNode = nextInt() - 1
      let rightNode = nextInt() - 1
      let roadCap = int64(nextInt())
      if leftNode != rightNode:
        adjacency[leftNode][rightNode] += roadCap
        adjacency[rightNode][leftNode] += roadCap
    let answer = globalMinCut(nodeCount)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
