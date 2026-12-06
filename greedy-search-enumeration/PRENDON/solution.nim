{.push checks: off.}
{.passC: "-O3".}

import tables

const flushBlockBytes = 1 shl 17
const maleGender = 1
const femaleGender = 2
const noGender = 0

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

proc isLowerLetter(character: char): bool =
  return character >= 'a' and character <= 'z'

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and not isLowerLetter(data[pos]):
    pos += 1
  let wordStart = pos
  while pos < data.len and isLowerLetter(data[pos]):
    pos += 1
  if pos == wordStart:
    return ""
  return data[wordStart ..< pos]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc getNameId(nameIds: var Table[string, int], nameCount: var int,
               name: string): int =
  if nameIds.hasKey(name):
    return nameIds[name]
  let freshId = nameCount
  nameIds[name] = freshId
  nameCount += 1
  return freshId

proc findRoot(unionParent: var seq[int], node: int): int =
  var current = node
  while unionParent[current] != current:
    current = unionParent[current]
  var compress = node
  while unionParent[compress] != compress:
    let nextNode = unionParent[compress]
    unionParent[compress] = current
    compress = nextNode
  return current

proc parentName(word: string, suffixLength: var int): string =
  if word.len >= 2 and word[word.len - 2] == 'j' and word[word.len - 1] == 'k':
    suffixLength = 2
    return word[0 ..< word.len - 2]
  if word.len >= 3 and word[word.len - 3] == 'g' and word[word.len - 2] == 'v' and
     word[word.len - 1] == 'w':
    suffixLength = 3
    return word[0 ..< word.len - 3]
  suffixLength = 0
  return ""

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let personCount = nextInt(inputData, scanPos)
  let nameLimit = 3 * personCount + 3
  var tableSize = 1
  while tableSize < 4 * nameLimit:
    tableSize = tableSize shl 1
  var nameIds = initTable[string, int](tableSize)
  var nameCount = 0
  var ownIds = newSeq[int](personCount)
  var firstParentIds = newSeq[int](personCount)
  var secondParentIds = newSeq[int](personCount)
  var listed = newSeq[bool](nameLimit)
  var genderOf = newSeq[int8](nameLimit)
  var isValid = true

  for personIndex in 0 .. personCount - 1:
    let ownWord = nextWord(inputData, scanPos)
    let firstWord = nextWord(inputData, scanPos)
    let secondWord = nextWord(inputData, scanPos)
    var firstSuffixLength = 0
    var secondSuffixLength = 0
    let firstParent = parentName(firstWord, firstSuffixLength)
    let secondParent = parentName(secondWord, secondSuffixLength)
    if firstSuffixLength == 0 or secondSuffixLength == 0 or
       firstSuffixLength != secondSuffixLength:
      isValid = false
    if firstParent.len == 0 or secondParent.len == 0 or firstParent == secondParent:
      isValid = false
    let ownId = getNameId(nameIds, nameCount, ownWord)
    if listed[ownId]:
      isValid = false
    listed[ownId] = true
    if firstSuffixLength == 2:
      genderOf[ownId] = int8(maleGender)
    elif firstSuffixLength == 3:
      genderOf[ownId] = int8(femaleGender)
    else:
      genderOf[ownId] = int8(noGender)
    ownIds[personIndex] = ownId
    firstParentIds[personIndex] = getNameId(nameIds, nameCount, firstParent)
    secondParentIds[personIndex] = getNameId(nameIds, nameCount, secondParent)

  if isValid:
    var partnerOf = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      partnerOf[nameIndex] = -1
    for personIndex in 0 .. personCount - 1:
      let firstParent = firstParentIds[personIndex]
      let secondParent = secondParentIds[personIndex]
      if partnerOf[firstParent] != -1 and partnerOf[firstParent] != secondParent:
        isValid = false
        break
      if partnerOf[secondParent] != -1 and partnerOf[secondParent] != firstParent:
        isValid = false
        break
      partnerOf[firstParent] = secondParent
      partnerOf[secondParent] = firstParent
      if listed[firstParent] and listed[secondParent] and
         genderOf[firstParent] == int8(maleGender) and
         genderOf[secondParent] == int8(maleGender):
        isValid = false
        break

  if isValid:
    var ownPairKey = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      ownPairKey[nameIndex] = -1
    for personIndex in 0 .. personCount - 1:
      let firstParent = firstParentIds[personIndex]
      let secondParent = secondParentIds[personIndex]
      var lowParent = firstParent
      var highParent = secondParent
      if lowParent > highParent:
        swap lowParent, highParent
      ownPairKey[ownIds[personIndex]] = lowParent * nameLimit + highParent
    for personIndex in 0 .. personCount - 1:
      let firstParent = firstParentIds[personIndex]
      let secondParent = secondParentIds[personIndex]
      if listed[firstParent] and listed[secondParent] and
         ownPairKey[firstParent] == ownPairKey[secondParent]:
        isValid = false
        break

  if isValid:
    var firstChild = newSeq[int](nameLimit)
    var nextEdge = newSeq[int](2 * personCount + 2)
    var edgeTarget = newSeq[int](2 * personCount + 2)
    var indegree = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      firstChild[nameIndex] = -1
    var edgeCount = 0
    for personIndex in 0 .. personCount - 1:
      let ownId = ownIds[personIndex]
      for parentIndex in 0 .. 1:
        var parentId = firstParentIds[personIndex]
        if parentIndex == 1:
          parentId = secondParentIds[personIndex]
        if listed[parentId]:
          edgeTarget[edgeCount] = ownId
          nextEdge[edgeCount] = firstChild[parentId]
          firstChild[parentId] = edgeCount
          indegree[ownId] += 1
          edgeCount += 1
    var queue = newSeq[int](personCount)
    var queueHead = 0
    var queueTail = 0
    for personIndex in 0 .. personCount - 1:
      if indegree[ownIds[personIndex]] == 0:
        queue[queueTail] = ownIds[personIndex]
        queueTail += 1
    var processedCount = 0
    while queueHead < queueTail:
      let currentId = queue[queueHead]
      queueHead += 1
      processedCount += 1
      var edgeIndex = firstChild[currentId]
      while edgeIndex != -1:
        let childId = edgeTarget[edgeIndex]
        indegree[childId] -= 1
        if indegree[childId] == 0:
          queue[queueTail] = childId
          queueTail += 1
        edgeIndex = nextEdge[edgeIndex]
    if processedCount != personCount:
      isValid = false

  if isValid:
    var unionParent = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      unionParent[nameIndex] = nameIndex

    for personIndex in 0 .. personCount - 1:
      let ownRoot = findRoot(unionParent, ownIds[personIndex])
      let firstRoot = findRoot(unionParent, firstParentIds[personIndex])
      if ownRoot != firstRoot:
        unionParent[firstRoot] = ownRoot
      let secondRoot = findRoot(unionParent, secondParentIds[personIndex])
      let mergedRoot = findRoot(unionParent, ownIds[personIndex])
      if mergedRoot != secondRoot:
        unionParent[secondRoot] = mergedRoot
    let baseRoot = findRoot(unionParent, ownIds[0])
    for personIndex in 1 .. personCount - 1:
      if findRoot(unionParent, ownIds[personIndex]) != baseRoot:
        isValid = false
        break

  if isValid:
    appendOutput("YES")
  else:
    appendOutput("NO")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
