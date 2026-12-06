{.push checks: off, optimization: speed.}
{.passC: "-O3".}

const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return signValue * value

let schoolCount = nextInt(inputData, scanPos)
while scanPos < inputData.len and inputData[scanPos] <= ' ':
  scanPos += 1

var colorSign = newSeq[int8](schoolCount + 1)
for schoolIndex in 1 .. schoolCount:
  if inputData[scanPos] == 'B':
    colorSign[schoolIndex] = 1
  else:
    colorSign[schoolIndex] = -1
  scanPos += 1

var happiness = newSeq[int64](schoolCount + 1)
for schoolIndex in 1 .. schoolCount:
  happiness[schoolIndex] = int64(nextInt(inputData, scanPos))

var parentSchool = newSeq[int32](schoolCount + 1)
var neighborDegree = newSeq[int32](schoolCount + 1)
for childSchool in 2 .. schoolCount:
  let parentValue = nextInt(inputData, scanPos)
  parentSchool[childSchool] = int32(parentValue)
  neighborDegree[parentValue] += 1
  neighborDegree[childSchool] += 1

var adjacencyStart = newSeq[int32](schoolCount + 2)
var runningIndex = 1
for schoolIndex in 1 .. schoolCount:
  adjacencyStart[schoolIndex] = int32(runningIndex)
  runningIndex += int(neighborDegree[schoolIndex])
adjacencyStart[schoolCount + 1] = int32(runningIndex)

var adjacencyTarget = newSeq[int32](2 * schoolCount)
var insertionCursor = newSeq[int32](schoolCount + 2)
for schoolIndex in 1 .. schoolCount:
  insertionCursor[schoolIndex] = adjacencyStart[schoolIndex]
for childSchool in 2 .. schoolCount:
  let parentValue = int(parentSchool[childSchool])
  adjacencyTarget[insertionCursor[parentValue]] = int32(childSchool)
  insertionCursor[parentValue] += 1
  adjacencyTarget[insertionCursor[childSchool]] = int32(parentValue)
  insertionCursor[childSchool] += 1

var isRemoved = newSeq[bool](schoolCount + 1)
var traversalParent = newSeq[int32](schoolCount + 1)
var subtreeSize = newSeq[int32](schoolCount + 1)
var largestChild = newSeq[int32](schoolCount + 1)
var nodeList = newSeq[int32](schoolCount + 2)
var nodeStack = newSeq[int32](schoolCount + 2)
var balanceStack = newSeq[int32](schoolCount + 2)
var weightStack = newSeq[int64](schoolCount + 2)
var branchList = newSeq[int32](schoolCount + 2)
var touchedList = newSeq[int32](schoolCount + 2)
var componentStart = newSeq[int32](schoolCount + 2)
var componentLength = newSeq[int32](schoolCount + 2)

let balanceOffset = schoolCount + 1
let balanceTableSize = 2 * schoolCount + 3
var bestWeight = newSeq[int64](balanceTableSize)
var bestStamp = newSeq[int32](balanceTableSize)
var branchWeight = newSeq[int64](balanceTableSize)
var branchStamp = newSeq[int32](balanceTableSize)
for index in 0 .. balanceTableSize - 1:
  bestStamp[index] = -1
  branchStamp[index] = -1

var stampCounter = 0'i32
var branchStampCounter = 0'i32
var bestAnswer: int64 = -(1'i64 shl 60)

var nodeCount = 0
var stackTop = 0
nodeStack[0] = 1
traversalParent[1] = 0
while stackTop >= 0:
  let currentSchool = int(nodeStack[stackTop])
  stackTop -= 1
  nodeList[nodeCount] = int32(currentSchool)
  nodeCount += 1
  subtreeSize[currentSchool] = 1
  largestChild[currentSchool] = 0
  var edgePos = int(adjacencyStart[currentSchool])
  let edgeEnd = int(adjacencyStart[currentSchool + 1])
  while edgePos < edgeEnd:
    let neighborSchool = int(adjacencyTarget[edgePos])
    if neighborSchool != int(traversalParent[currentSchool]) and not isRemoved[neighborSchool]:
      traversalParent[neighborSchool] = int32(currentSchool)
      stackTop += 1
      nodeStack[stackTop] = int32(neighborSchool)
    edgePos += 1

var decompositionTop = 0
componentStart[0] = 0
componentLength[0] = int32(nodeCount)

while decompositionTop >= 0:
  let startIndex = int(componentStart[decompositionTop])
  let componentTotal = int(componentLength[decompositionTop])
  decompositionTop -= 1

  var centroidSchool = int(nodeList[startIndex])
  var bestSplit = componentTotal + 1
  for reverseIndex in countdown(startIndex + componentTotal - 1, startIndex):
    let currentSchool = int(nodeList[reverseIndex])
    var largestPart = componentTotal - int(subtreeSize[currentSchool])
    if int(largestChild[currentSchool]) > largestPart:
      largestPart = int(largestChild[currentSchool])
    if largestPart < bestSplit:
      bestSplit = largestPart
      centroidSchool = currentSchool
    if reverseIndex > startIndex:
      let parentValue = int(traversalParent[currentSchool])
      subtreeSize[parentValue] += subtreeSize[currentSchool]
      if subtreeSize[currentSchool] > largestChild[parentValue]:
        largestChild[parentValue] = subtreeSize[currentSchool]

  isRemoved[centroidSchool] = true
  stampCounter += 1
  let centroidSign = int(colorSign[centroidSchool])
  let centroidHappiness = happiness[centroidSchool]
  let centroidBalance = centroidSign + balanceOffset
  bestWeight[centroidBalance] = centroidHappiness
  bestStamp[centroidBalance] = stampCounter
  var touchedCount = 1
  touchedList[0] = int32(centroidBalance)

  var writeIndex = startIndex
  var centroidEdge = int(adjacencyStart[centroidSchool])
  let centroidEdgeEnd = int(adjacencyStart[centroidSchool + 1])
  while centroidEdge < centroidEdgeEnd:
    let branchSchool = int(adjacencyTarget[centroidEdge])
    centroidEdge += 1
    if isRemoved[branchSchool]:
      continue
    let branchStart = writeIndex
    branchStampCounter += 1
    var branchCount = 0
    var branchTop = 0
    nodeStack[0] = int32(branchSchool)
    balanceStack[0] = int32(centroidSign + int(colorSign[branchSchool]))
    weightStack[0] = centroidHappiness + happiness[branchSchool]
    traversalParent[branchSchool] = int32(centroidSchool)
    while branchTop >= 0:
      let currentSchool = int(nodeStack[branchTop])
      let currentBalance = int(balanceStack[branchTop])
      let currentWeight = weightStack[branchTop]
      branchTop -= 1
      nodeList[writeIndex] = int32(currentSchool)
      writeIndex += 1
      subtreeSize[currentSchool] = 1
      largestChild[currentSchool] = 0
      let targetBalance = centroidSign - currentBalance + balanceOffset
      if bestStamp[targetBalance] == stampCounter:
        let candidateAnswer = currentWeight + bestWeight[targetBalance] - centroidHappiness
        if candidateAnswer > bestAnswer:
          bestAnswer = candidateAnswer
      let storageBalance = currentBalance + balanceOffset
      if branchStamp[storageBalance] != branchStampCounter:
        branchStamp[storageBalance] = branchStampCounter
        branchWeight[storageBalance] = currentWeight
        branchList[branchCount] = int32(storageBalance)
        branchCount += 1
      elif currentWeight > branchWeight[storageBalance]:
        branchWeight[storageBalance] = currentWeight
      var edgePos = int(adjacencyStart[currentSchool])
      let edgeEnd = int(adjacencyStart[currentSchool + 1])
      while edgePos < edgeEnd:
        let neighborSchool = int(adjacencyTarget[edgePos])
        if neighborSchool != int(traversalParent[currentSchool]) and not isRemoved[neighborSchool]:
          traversalParent[neighborSchool] = int32(currentSchool)
          branchTop += 1
          nodeStack[branchTop] = int32(neighborSchool)
          balanceStack[branchTop] = int32(currentBalance + int(colorSign[neighborSchool]))
          weightStack[branchTop] = currentWeight + happiness[neighborSchool]
        edgePos += 1
    for listIndex in 0 .. branchCount - 1:
      let storageBalance = int(branchList[listIndex])
      if bestStamp[storageBalance] != stampCounter or branchWeight[storageBalance] > bestWeight[storageBalance]:
        bestStamp[storageBalance] = stampCounter
        bestWeight[storageBalance] = branchWeight[storageBalance]
        touchedList[touchedCount] = int32(storageBalance)
        touchedCount += 1
    if writeIndex > branchStart:
      decompositionTop += 1
      componentStart[decompositionTop] = int32(branchStart)
      componentLength[decompositionTop] = int32(writeIndex - branchStart)

  for listIndex in 0 .. touchedCount - 1:
    bestStamp[int(touchedList[listIndex])] = -1

var outputBuffer = $bestAnswer
outputBuffer.add '\n'
stdout.write outputBuffer
