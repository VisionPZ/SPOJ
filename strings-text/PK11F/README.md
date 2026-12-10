# PK11F — Spelling Suggestion (SPOJ)

<https://www.spoj.com/problems/PK11F/>

## Problem

For each query word, find the smallest weighted edit distance to any dictionary word and list every dictionary word that reaches that distance. Substitution costs one for listed keyboard neighbors and two otherwise; insertion, deletion, and adjacent transposition cost two.

Input has three parts separated by blank lines: near-substitution rules, dictionary words, and query words. Each rule gives one character followed by its near substitutes. Print word:distance:matches per query, with matches sorted in ascending order and separated by one space.

| item | bound |
|---|---|
| near rules | up to 150 |
| dictionary words | up to 150000 |
| query words | up to 5000 |
| word length | under 100 characters |
| judge limit | 12880 ms, 1536 MB |

The dictionary and query counts make repeated full scans costly, so each comparison needs a tight bound.

Sample input:

```
a AqQsSzZ
b BgGvVnN
p P0);:oO[{
r R4$fFeEtT
z ZaAxX

a
A
b
B
Z
angel
angle
anger
angry
ABC

x
s
z
xx
xxx
angre
angri
angrt
angel
ACB
BAC
CAB
```

Sample output:

```
x:2:A B Z a b
s:1:a
z:1:A Z a
xx:4:A B Z a b
xxx:6:A ABC B Z a b
angre:2:anger angle angry
angri:2:angry
angrt:2:anger angry
angel:0:angel
ACB:2:ABC
BAC:2:ABC
CAB:4:A ABC B
```

## Idea

Sort the dictionary into a trie, so words with the same prefix share one path. For a query, walk that trie once and carry the edit-distance row for the current prefix. A row whose smallest value is already above the best distance can stop the whole subtree, like abandoning a road once it is longer than the best route found.

The DP row uses four moves: delete a dictionary character (cost 2), insert one (cost 2), substitute a query character (cost 1 or 2), and swap two adjacent characters (cost 2). Each terminal node tests the last cell of its row and remembers the smallest distance and every word that reaches it.

Scanning all 150000 words for each of 5000 queries would cost O(D · Q · L²). The shared trie plus the row bound removes most of that work, and one pass collects all best matches.

## Why It Works

1. A trie node at depth i represents one dictionary prefix of length i.
2. The DP row for that prefix is exactly the edit distance to every prefix of the query.
3. Extending a prefix adds one row in O(L), using the two rows above it.
4. The minimum of a row can only grow as the prefix grows, so a row above the current best can never lead to a better match.
5. A word length outside the best distance's reach cannot improve, so the subtree's smallest and largest word lengths prune it too.
6. A terminal node's last row cell is the distance to that dictionary word.
7. Every visited terminal compares its distance with the current best and replaces or extends the match list.

| term | meaning |
|---|---|
| `nodeFirstChild` | first child of a trie node, in sorted word order |
| `nodeDepth` | length of the prefix at a node |
| `subtreeMinLength` | shortest dictionary word below a node |
| `subtreeMaxLength` | longest dictionary word below a node |
| `dpRows` | one DP row per depth, reused between branches |
| `matchedWordIndexes` | dictionary entries at the current best distance |

For the sample, the query `angre` reaches `anger` by swapping the last two letters, cost 2. The words `angle` and `angry` also cost 2 through one far substitution. The trie visits their shared `ang` prefix once and reports all three.

A query equal to a dictionary word stops at distance zero, because no score can beat it.

## Code

**Costs and input.** The rule table turns each character pair into a substitution cost.

```nim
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

```

**Sorted trie build.** Words arrive sorted, so each new word shares a prefix with the previous one and only the tail creates nodes.

```nim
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

```

**One row per trie node.** The row bound and the subtree length bounds stop whole branches early.

```nim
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

```

**Query loop and matches.** Each query resets the best distance, walks the trie, and prints the sorted matches.

```nim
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

```

## Complexity

Let D be the dictionary words, Q the queries, and L the longest word.

| phase | time | space |
|---|---|---|
| rule table | O(total rule characters) | O(256² bits) |
| sort and trie build | O(D log D + total word bytes) | O(total word bytes) |
| one query | O(visited nodes · L) | O(L²) rows |
| output | O(matches log matches) | O(matches) |

| measure | Big O |
|---|---|
| time | O(D log D + Q · visited · L) |
| space | O(total word bytes + L²) |

Scanning every dictionary word per query would cost O(Q · D · L²); the shared trie and the row bound cut the visited node count.
