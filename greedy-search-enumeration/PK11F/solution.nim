{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const unreachableCost = 1000000

var nearSubstitution: array[0..255, array[0..255, bool]]

proc substitutionCost(firstCharacter, secondCharacter: char): int =
  if firstCharacter == secondCharacter:
    return 0
  if nearSubstitution[int(firstCharacter)][int(secondCharacter)]:
    return 1
  return 2

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextLine(data: string, pos: var int): string =
  var lineText = ""
  while pos < data.len and data[pos] != '\n':
    if data[pos] != '\r':
      lineText.add data[pos]
    pos += 1
  if pos < data.len:
    pos += 1
  return lineText

proc trimmed(text: string): string =
  var firstIndex = 0
  var lastIndex = text.len - 1
  while firstIndex <= lastIndex and text[firstIndex] <= ' ':
    firstIndex += 1
  while lastIndex >= firstIndex and text[lastIndex] <= ' ':
    lastIndex -= 1
  if firstIndex > lastIndex:
    return ""
  return text[firstIndex .. lastIndex]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var textLines = newSeq[string]()
while scanPos < inputData.len:
  textLines.add nextLine(inputData, scanPos)

var lineIndex = 0
while lineIndex < textLines.len and trimmed(textLines[lineIndex]) != "":
  let ruleText = trimmed(textLines[lineIndex])
  let ruleCharacter = ruleText[0]
  var fieldIndex = 1
  while fieldIndex < ruleText.len and ruleText[fieldIndex] <= ' ':
    fieldIndex += 1
  while fieldIndex < ruleText.len:
    if ruleText[fieldIndex] > ' ':
      nearSubstitution[int(ruleCharacter)][int(ruleText[fieldIndex])] = true
      nearSubstitution[int(ruleText[fieldIndex])][int(ruleCharacter)] = true
    fieldIndex += 1
  lineIndex += 1

while lineIndex < textLines.len and trimmed(textLines[lineIndex]) == "":
  lineIndex += 1

var dictionaryWords = newSeq[string]()
while lineIndex < textLines.len and trimmed(textLines[lineIndex]) != "":
  dictionaryWords.add trimmed(textLines[lineIndex])
  lineIndex += 1

while lineIndex < textLines.len and trimmed(textLines[lineIndex]) == "":
  lineIndex += 1

var queryWords = newSeq[string]()
while lineIndex < textLines.len:
  let wordText = trimmed(textLines[lineIndex])
  if wordText != "":
    queryWords.add wordText
  lineIndex += 1

dictionaryWords.sort(proc(leftWord, rightWord: string): int = cmp(leftWord, rightWord))

var nodeCharacter = newSeq[char]()
var nodeParent = newSeq[int]()
var nodeFirstChild = newSeq[int]()
var nodeLastChild = newSeq[int]()
var nodeNextSibling = newSeq[int]()
var nodeDepth = newSeq[int]()
var nodeIsWord = newSeq[bool]()
var nodeWordIndex = newSeq[int]()
var subtreeMinLength = newSeq[int]()
var subtreeMaxLength = newSeq[int]()

proc createNode(character: char, parentIndex: int): int =
  nodeCharacter.add character
  nodeParent.add parentIndex
  nodeFirstChild.add -1
  nodeLastChild.add -1
  nodeNextSibling.add -1
  nodeDepth.add(if parentIndex < 0: 0 else: nodeDepth[parentIndex] + 1)
  nodeIsWord.add false
  nodeWordIndex.add -1
  subtreeMinLength.add(unreachableCost)
  subtreeMaxLength.add(-1)
  return nodeCharacter.len - 1

proc buildTrie() =
  discard createNode('\0', -1)
  var previousWord = ""
  var path = @[0]
  for wordIndex in 0 .. dictionaryWords.len - 1:
    let word = dictionaryWords[wordIndex]
    var commonLength = 0
    let commonLimit = min(previousWord.len, word.len)
    while commonLength < commonLimit and previousWord[commonLength] == word[commonLength]:
      commonLength += 1
    path.setLen(commonLength + 1)
    for position in commonLength .. word.len - 1:
      let parentIndex = path[path.len - 1]
      let freshNode = createNode(word[position], parentIndex)
      if nodeFirstChild[parentIndex] == -1:
        nodeFirstChild[parentIndex] = freshNode
      else:
        nodeNextSibling[nodeLastChild[parentIndex]] = freshNode
      nodeLastChild[parentIndex] = freshNode
      path.add freshNode
    let terminalNode = path[path.len - 1]
    nodeIsWord[terminalNode] = true
    nodeWordIndex[terminalNode] = wordIndex
    previousWord = word
  for nodeIndex in countdown(nodeCharacter.len - 1, 0):
    if nodeIsWord[nodeIndex]:
      if nodeDepth[nodeIndex] < subtreeMinLength[nodeIndex]:
        subtreeMinLength[nodeIndex] = nodeDepth[nodeIndex]
      if nodeDepth[nodeIndex] > subtreeMaxLength[nodeIndex]:
        subtreeMaxLength[nodeIndex] = nodeDepth[nodeIndex]
    let parentIndex = nodeParent[nodeIndex]
    if parentIndex >= 0:
      if subtreeMinLength[nodeIndex] < subtreeMinLength[parentIndex]:
        subtreeMinLength[parentIndex] = subtreeMinLength[nodeIndex]
      if subtreeMaxLength[nodeIndex] > subtreeMaxLength[parentIndex]:
        subtreeMaxLength[parentIndex] = subtreeMaxLength[nodeIndex]

buildTrie()

var bestDistance = 0
var matchedWordIndexes = newSeq[int]()
var dpRows = newSeq[int]()
var rowWidth = 0
var queryText = ""
var queryLength = 0

proc visitTrie(nodeIndex: int) =
  let depth = nodeDepth[nodeIndex]
  if depth > 0:
    let rowBase = depth * rowWidth
    let previousBase = (depth - 1) * rowWidth
    let olderBase = (depth - 2) * rowWidth
    let currentCharacter = nodeCharacter[nodeIndex]
    let previousCharacter = if depth >= 2: nodeCharacter[nodeParent[nodeIndex]] else: '\0'
    var rowMinimum = 2 * depth
    dpRows[rowBase] = rowMinimum
    for columnIndex in 1 .. rowWidth - 1:
      var cellValue = dpRows[previousBase + columnIndex] + 2
      let insertValue = dpRows[rowBase + columnIndex - 1] + 2
      if insertValue < cellValue:
        cellValue = insertValue
      let changeValue = dpRows[previousBase + columnIndex - 1] +
                        substitutionCost(currentCharacter, queryText[columnIndex - 1])
      if changeValue < cellValue:
        cellValue = changeValue
      if depth >= 2 and columnIndex >= 2 and
         currentCharacter == queryText[columnIndex - 2] and
         previousCharacter == queryText[columnIndex - 1]:
        let swapValue = dpRows[olderBase + columnIndex - 2] + 2
        if swapValue < cellValue:
          cellValue = swapValue
      dpRows[rowBase + columnIndex] = cellValue
      if cellValue < rowMinimum:
        rowMinimum = cellValue
    if rowMinimum > bestDistance:
      return
    if 2 * (queryLength - subtreeMaxLength[nodeIndex]) > bestDistance or
       2 * (subtreeMinLength[nodeIndex] - queryLength) > bestDistance:
      return
    if nodeIsWord[nodeIndex]:
      let candidateDistance = dpRows[rowBase + rowWidth - 1]
      if candidateDistance < bestDistance:
        bestDistance = candidateDistance
        matchedWordIndexes.setLen(0)
        matchedWordIndexes.add nodeWordIndex[nodeIndex]
      elif candidateDistance == bestDistance:
        matchedWordIndexes.add nodeWordIndex[nodeIndex]
  if bestDistance == 0:
    return
  var childIndex = nodeFirstChild[nodeIndex]
  while childIndex != -1:
    visitTrie(childIndex)
    childIndex = nodeNextSibling[childIndex]

var longestWordLength = 0
for word in dictionaryWords:
  if word.len > longestWordLength:
    longestWordLength = word.len
var longestQueryLength = 0
for word in queryWords:
  if word.len > longestQueryLength:
    longestQueryLength = word.len
dpRows = newSeq[int]((longestWordLength + 3) * (longestQueryLength + 1))

for queryIndex in 0 .. queryWords.len - 1:
  queryText = queryWords[queryIndex]
  queryLength = queryText.len
  rowWidth = queryLength + 1
  for columnIndex in 0 .. rowWidth - 1:
    dpRows[columnIndex] = 2 * columnIndex
  bestDistance = 2 * max(queryLength, longestWordLength)
  matchedWordIndexes.setLen(0)
  if dictionaryWords.len > 0:
    visitTrie(0)
  var matchTexts = newSeq[string](matchedWordIndexes.len)
  for matchIndex in 0 .. matchedWordIndexes.len - 1:
    matchTexts[matchIndex] = dictionaryWords[matchedWordIndexes[matchIndex]]
  matchTexts.sort(proc(leftWord, rightWord: string): int = cmp(leftWord, rightWord))
  appendOutput(queryText)
  appendOutput(":")
  appendOutput($bestDistance)
  appendOutput(":")
  for matchIndex in 0 .. matchTexts.len - 1:
    if matchIndex > 0:
      appendOutput(" ")
    appendOutput(matchTexts[matchIndex])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
