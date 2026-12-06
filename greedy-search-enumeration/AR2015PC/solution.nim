{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infinityDistance = int64(1 shl 60)
const specialBlock = 8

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

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  let queryCount = nextInt(inputData, scanPos)

  var treeHead = newSeq[int](nodeCount + 1)
  var nodeIndex = 1
  while nodeIndex <= nodeCount:
    treeHead[nodeIndex] = -1
    nodeIndex += 1
  var treeTo = newSeq[int](2 * max(0, nodeCount - 1))
  var treeNext = newSeq[int](2 * max(0, nodeCount - 1))
  var treeWeight = newSeq[int](2 * max(0, nodeCount - 1))
  var unionParent = newSeq[int](nodeCount + 1)
  nodeIndex = 1
  while nodeIndex <= nodeCount:
    unionParent[nodeIndex] = nodeIndex
    nodeIndex += 1

  var extraFrom = newSeq[int](0)
  var extraTo = newSeq[int](0)
  var extraWeight = newSeq[int](0)
  var treeEdgeCount = 0

  proc findRoot(startNode: int): int =
    var currentNode = startNode
    while unionParent[currentNode] != currentNode:
      unionParent[currentNode] = unionParent[unionParent[currentNode]]
      currentNode = unionParent[currentNode]
    return currentNode

  var roadIndex = 0
  while roadIndex < roadCount:
    let roadFrom = nextInt(inputData, scanPos)
    let roadTo = nextInt(inputData, scanPos)
    let roadLength = nextInt(inputData, scanPos)
    let fromRoot = findRoot(roadFrom)
    let toRoot = findRoot(roadTo)
    if fromRoot != toRoot:
      unionParent[fromRoot] = toRoot
      treeTo[treeEdgeCount] = roadTo
      treeWeight[treeEdgeCount] = roadLength
      treeNext[treeEdgeCount] = treeHead[roadFrom]
      treeHead[roadFrom] = treeEdgeCount
      treeEdgeCount += 1
      treeTo[treeEdgeCount] = roadFrom
      treeWeight[treeEdgeCount] = roadLength
      treeNext[treeEdgeCount] = treeHead[roadTo]
      treeHead[roadTo] = treeEdgeCount
      treeEdgeCount += 1
    else:
      extraFrom.add roadFrom
      extraTo.add roadTo
      extraWeight.add roadLength
    roadIndex += 1

  var nodeDepths = newSeq[int](nodeCount + 1)
  var rootDistances = newSeq[int64](nodeCount + 1)
  var parentNodes = newSeq[int](nodeCount + 1)
  var parentWeights = newSeq[int](nodeCount + 1)
  var firstOccurrence = newSeq[int](nodeCount + 1)
  nodeIndex = 1
  while nodeIndex <= nodeCount:
    firstOccurrence[nodeIndex] = -1
    nodeIndex += 1

  var eulerNodes = newSeq[int](2 * nodeCount)
  var eulerDepths = newSeq[int](2 * nodeCount)
  var traversalOrder = newSeq[int](nodeCount)
  var orderLength = 0
  var stackNodes = newSeq[int](0)
  var stackEdges = newSeq[int](0)
  var eulerLength = 0
  var rootNode = 1
  eulerNodes[0] = rootNode
  eulerDepths[0] = 0
  firstOccurrence[rootNode] = 0
  traversalOrder[0] = rootNode
  orderLength = 1
  eulerLength = 1
  stackNodes.add rootNode
  stackEdges.add treeHead[rootNode]
  while stackNodes.len > 0:
    let topIndex = stackNodes.len - 1
    let currentNode = stackNodes[topIndex]
    var edgeIndex = stackEdges[topIndex]
    while edgeIndex != -1 and treeTo[edgeIndex] == parentNodes[currentNode]:
      edgeIndex = treeNext[edgeIndex]
    if edgeIndex == -1:
      stackNodes.setLen(topIndex)
      stackEdges.setLen(topIndex)
      if stackNodes.len > 0:
        let parentNode = stackNodes[stackNodes.len - 1]
        eulerNodes[eulerLength] = parentNode
        eulerDepths[eulerLength] = nodeDepths[parentNode]
        eulerLength += 1
    else:
      stackEdges[topIndex] = treeNext[edgeIndex]
      let childNode = treeTo[edgeIndex]
      parentNodes[childNode] = currentNode
      parentWeights[childNode] = treeWeight[edgeIndex]
      nodeDepths[childNode] = nodeDepths[currentNode] + 1
      rootDistances[childNode] = rootDistances[currentNode] + int64(treeWeight[edgeIndex])
      firstOccurrence[childNode] = eulerLength
      eulerNodes[eulerLength] = childNode
      eulerDepths[eulerLength] = nodeDepths[childNode]
      eulerLength += 1
      traversalOrder[orderLength] = childNode
      orderLength += 1
      stackNodes.add childNode
      stackEdges.add treeHead[childNode]

  var logValues = newSeq[int](eulerLength + 1)
  var logIndex = 2
  while logIndex <= eulerLength:
    logValues[logIndex] = logValues[logIndex div 2] + 1
    logIndex += 1
  var rmqLevels = logValues[eulerLength] + 1
  var rmqTable = newSeq[seq[int]](rmqLevels)
  var rmqBase = newSeq[int](eulerLength)
  var positionIndex = 0
  while positionIndex < eulerLength:
    rmqBase[positionIndex] = positionIndex
    positionIndex += 1
  rmqTable[0] = rmqBase
  var rmqLevel = 1
  while rmqLevel < rmqLevels:
    let previous = rmqTable[rmqLevel - 1]
    let halfSpan = 1 shl (rmqLevel - 1)
    let currentLength = eulerLength - (1 shl rmqLevel) + 1
    var current = newSeq[int](max(0, currentLength))
    positionIndex = 0
    while positionIndex < currentLength:
      let leftIndex = previous[positionIndex]
      let rightIndex = previous[positionIndex + halfSpan]
      if eulerDepths[leftIndex] <= eulerDepths[rightIndex]:
        current[positionIndex] = leftIndex
      else:
        current[positionIndex] = rightIndex
      positionIndex += 1
    rmqTable[rmqLevel] = current
    rmqLevel += 1

  proc treeDistance(firstNode: int, secondNode: int): int64 =
    var leftPosition = firstOccurrence[firstNode]
    var rightPosition = firstOccurrence[secondNode]
    if leftPosition > rightPosition:
      swap leftPosition, rightPosition
    let spanLevel = logValues[rightPosition - leftPosition + 1]
    let leftMinimum = rmqTable[spanLevel][leftPosition]
    let rightMinimum = rmqTable[spanLevel][rightPosition - (1 shl spanLevel) + 1]
    var meetingNode = eulerNodes[leftMinimum]
    if eulerDepths[rightMinimum] < eulerDepths[leftMinimum]:
      meetingNode = eulerNodes[rightMinimum]
    return rootDistances[firstNode] + rootDistances[secondNode] - 2 * rootDistances[meetingNode]

  var specialNodes = newSeq[int](0)
  var specialMark = newSeq[bool](nodeCount + 1)
  var extraIndex = 0
  while extraIndex < extraFrom.len:
    let firstNode = extraFrom[extraIndex]
    let secondNode = extraTo[extraIndex]
    if not specialMark[firstNode]:
      specialMark[firstNode] = true
      specialNodes.add firstNode
    if not specialMark[secondNode]:
      specialMark[secondNode] = true
      specialNodes.add secondNode
    extraIndex += 1

  let specialCount = specialNodes.len
  var specialDistances = newSeq[int64](specialCount * specialCount)
  var firstSpecial = 0
  while firstSpecial < specialCount:
    var secondSpecial = 0
    while secondSpecial < specialCount:
      if firstSpecial == secondSpecial:
        specialDistances[firstSpecial * specialCount + secondSpecial] = 0
      else:
        specialDistances[firstSpecial * specialCount + secondSpecial] =
          treeDistance(specialNodes[firstSpecial], specialNodes[secondSpecial])
      secondSpecial += 1
    firstSpecial += 1
  extraIndex = 0
  while extraIndex < extraFrom.len:
    let fromNode = extraFrom[extraIndex]
    let toNode = extraTo[extraIndex]
    let shortcutLength = int64(extraWeight[extraIndex])
    var fromSpecial = 0
    var toSpecial = 0
    var searchIndex = 0
    while searchIndex < specialNodes.len:
      if specialNodes[searchIndex] == fromNode:
        fromSpecial = searchIndex
      if specialNodes[searchIndex] == toNode:
        toSpecial = searchIndex
      searchIndex += 1
    if shortcutLength < specialDistances[fromSpecial * specialCount + toSpecial]:
      specialDistances[fromSpecial * specialCount + toSpecial] = shortcutLength
      specialDistances[toSpecial * specialCount + fromSpecial] = shortcutLength
    extraIndex += 1

  var middleSpecial = 0
  while middleSpecial < specialCount:
    var fromSpecial = 0
    while fromSpecial < specialCount:
      let firstLeg = specialDistances[fromSpecial * specialCount + middleSpecial]
      if firstLeg < infinityDistance:
        var toSpecial = 0
        while toSpecial < specialCount:
          let candidateDistance = firstLeg + specialDistances[middleSpecial * specialCount + toSpecial]
          if candidateDistance < specialDistances[fromSpecial * specialCount + toSpecial]:
            specialDistances[fromSpecial * specialCount + toSpecial] = candidateDistance
          toSpecial += 1
      fromSpecial += 1
    middleSpecial += 1

  var queryMeet = newSeq[int](queryCount)
  var queryTarget = newSeq[int](queryCount)
  var queryIndex = 0
  while queryIndex < queryCount:
    queryMeet[queryIndex] = nextInt(inputData, scanPos)
    queryTarget[queryIndex] = nextInt(inputData, scanPos)
    queryIndex += 1

  appendOutput("Case " & $caseIndex & ":")
  outputBuffer.add '\n'

  var nodeToSource = newSeq[int](nodeCount + 1)
  nodeIndex = 1
  while nodeIndex <= nodeCount:
    nodeToSource[nodeIndex] = -1
    nodeIndex += 1
  var sourceList = newSeq[int](0)
  queryIndex = 0
  while queryIndex < queryCount:
    let meetNode = queryMeet[queryIndex]
    if nodeToSource[meetNode] < 0:
      nodeToSource[meetNode] = sourceList.len
      sourceList.add meetNode
    queryIndex += 1

  var plainDistances = newSeq[int64](nodeCount * specialCount)
  var plainIndex = 0
  while plainIndex < plainDistances.len:
    plainDistances[plainIndex] = infinityDistance
    plainIndex += 1
  var special = 0
  while special < specialCount:
    plainDistances[(specialNodes[special] - 1) * specialCount + special] = 0
    special += 1

  var orderPosition = orderLength - 1
  while orderPosition > 0:
    let currentNode = traversalOrder[orderPosition]
    let parentNode = parentNodes[currentNode]
    if parentNode != 0:
      let edgeLength = int64(parentWeights[currentNode])
      let currentBase = (currentNode - 1) * specialCount
      let parentBase = (parentNode - 1) * specialCount
      var distanceSpecial = 0
      while distanceSpecial < specialCount:
        let candidateDistance = plainDistances[currentBase + distanceSpecial] + edgeLength
        if candidateDistance < plainDistances[parentBase + distanceSpecial]:
          plainDistances[parentBase + distanceSpecial] = candidateDistance
        distanceSpecial += 1
    orderPosition -= 1
  orderPosition = 1
  while orderPosition < orderLength:
    let currentNode = traversalOrder[orderPosition]
    let parentNode = parentNodes[currentNode]
    if parentNode != 0:
      let edgeLength = int64(parentWeights[currentNode])
      let currentBase = (currentNode - 1) * specialCount
      let parentBase = (parentNode - 1) * specialCount
      var distanceSpecial = 0
      while distanceSpecial < specialCount:
        let candidateDistance = plainDistances[parentBase + distanceSpecial] + edgeLength
        if candidateDistance < plainDistances[currentBase + distanceSpecial]:
          plainDistances[currentBase + distanceSpecial] = candidateDistance
        distanceSpecial += 1
    orderPosition += 1

  var sourceBest = newSeq[int64](sourceList.len * specialCount)
  var sourceIndex = 0
  while sourceIndex < sourceList.len:
    let sourceNode = sourceList[sourceIndex]
    let sourceBase = (sourceNode - 1) * specialCount
    var targetSpecial = 0
    while targetSpecial < specialCount:
      var bestDistance = infinityDistance
      var innerSpecial = 0
      while innerSpecial < specialCount:
        let candidateDistance = specialDistances[innerSpecial * specialCount + targetSpecial] +
          plainDistances[sourceBase + innerSpecial]
        if candidateDistance < bestDistance:
          bestDistance = candidateDistance
        innerSpecial += 1
      sourceBest[sourceIndex * specialCount + targetSpecial] = bestDistance
      targetSpecial += 1
    sourceIndex += 1

  queryIndex = 0
  while queryIndex < queryCount:
    let meetNode = queryMeet[queryIndex]
    let targetNode = queryTarget[queryIndex]
    let sourcePosition = nodeToSource[meetNode]
    var answer = treeDistance(meetNode, targetNode)
    var specialIndex = 0
    let targetBase = (targetNode - 1) * specialCount
    while specialIndex < specialCount:
      let candidateDistance = sourceBest[sourcePosition * specialCount + specialIndex] +
        plainDistances[targetBase + specialIndex]
      if candidateDistance < answer:
        answer = candidateDistance
      specialIndex += 1
    appendOutput($answer)
    outputBuffer.add '\n'
    queryIndex += 1

stdout.write outputBuffer
outputBuffer.setLen 0
