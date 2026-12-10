# SORTOUT — Mahammad and strings (SPOJ)
<https://www.spoj.com/problems/SORTOUT/>

## Problem

Given a collection of strings and several query strings, report how many collection strings are lexicographically smaller than or equal to each query. Treat the collection like a sorted dictionary and locate the last entry that does not pass the query word.

| item | bound |
|---|---|
| input strings N | positive, total length at most 200000 |
| queries Q | positive, total length at most 200000 |
| characters | lowercase English letters |
| judge limit | 100 ms, 1536 MB |

All strings are whitespace-free, and the first line holds `N` then `Q`.

Sample input:

```
4 3
fury
fuzzy
dizzy
future
fuzz
evil
freeze
```

Sample output:

```
3
1
1
```

## Idea

Build one letter tree (a trie) from the collection, like a phone book that branches one letter at a time. At every node, a prefix sum counts how many collection words pass through each smaller letter. A query then walks its own letters and adds a prefix sum at each step, which gives the answer in one pass over the query.

A sorted array with a binary search would also work, but sorting costs O(N log N) and each comparison can scan a long common prefix. The trie costs O(total input length) to build, and each query costs its own length. Prefix sums remove the 26-letter inner loop from every query character.

One tree build plus one walk per query replaces repeated string comparisons.

## Why It Works

1. A path from the root spells a prefix of a collection word.
2. `subtreeCounts[node]` is the number of words that pass through that node.
3. At a query character, every collection word through a smaller child is lexicographically smaller at that position.
4. `terminalCounts[node]` adds words that end exactly at the current prefix.
5. After the last query character, the terminal count of the final node adds the equal words.

| term | meaning |
|---|---|
| `childNodes` | 26 child links per trie node |
| `subtreeCounts` | words passing through a node |
| `terminalCounts` | words ending at a node |
| `prefixCounts` | sum of smaller-child subtree counts |
| `answer` | number of collection words not greater than the query |

The worked example uses the sample collection.

| query | walk | smaller-prefix adds | final add | answer |
|---|---|---|---|---|
| `fuzz` | f, u, z, z | 0, 1, 0, 1 | 1 | 3 |
| `evil` | e | 1 | 0 | 1 |
| `freeze` | f, r | 0, 0 | 1 | 1 |

The prefix table is built once, after all insertions, by a pass over every node and its 26 letter slots.

## Code

**Input and trie storage.** One buffered read feeds the scanner, and each node stores 26 child links.

```nim
{.push checks: off.}
{.passC: "-O3".}

const alphabetSize = 26
const letterBase = ord('a')
const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1

var childNodes = newSeq[array[alphabetSize, int32]](1)
var terminalCounts = newSeq[int32](1)
var subtreeCounts = newSeq[int32](1)
var prefixCounts = newSeq[array[alphabetSize, int32]](1)
for letterIndex in 0 .. alphabetSize - 1:
  childNodes[0][letterIndex] = -1

proc newNode(): int =
  var emptyChildren: array[alphabetSize, int32]
  var emptyPrefix: array[alphabetSize, int32]
  for letterIndex in 0 .. alphabetSize - 1:
    emptyChildren[letterIndex] = -1
  childNodes.add emptyChildren
  terminalCounts.add 0
  subtreeCounts.add 0
  prefixCounts.add emptyPrefix
  return childNodes.len - 1
```

`-1` marks an absent child. A new node appends three parallel arrays. The root starts empty.

**Insertion.** Each collection word walks the tree, creating nodes as needed.

```nim
let wordCount = nextInt(inputData, scanPos)
let queryCount = nextInt(inputData, scanPos)

for wordIndex in 0 .. wordCount - 1:
  skipSpace(inputData, scanPos)
  var node = 0
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    let letterIndex = int(inputData[scanPos]) - letterBase
    let nextNode = childNodes[node][letterIndex]
    if nextNode == -1:
      let createdNode = newNode()
      childNodes[node][letterIndex] = int32(createdNode)
      node = createdNode
    else:
      node = int(nextNode)
    subtreeCounts[node] += 1
    scanPos += 1
  terminalCounts[node] += 1
```

`subtreeCounts` increases on every step, so it counts words that share the prefix. The terminal count records a complete word.

**Prefix table.** One pass turns child counts into running sums over letters.

```nim
for node in 0 .. childNodes.len - 1:
  var running: int32 = 0
  for letterIndex in 0 .. alphabetSize - 1:
    let childNode = childNodes[node][letterIndex]
    if childNode != -1:
      running += subtreeCounts[childNode]
    prefixCounts[node][letterIndex] = running
```

`prefixCounts[node][k]` is the number of words through children `0` to `k`. A query reads one entry instead of scanning 26 children.

**Query walk.** Each query adds the smaller-letter prefix and follows its own edge.

```nim
for queryIndex in 0 .. queryCount - 1:
  skipSpace(inputData, scanPos)
  var node = 0
  var answer: int64 = 0
  var alive = true
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    let letterIndex = int(inputData[scanPos]) - letterBase
    if letterIndex > 0:
      answer += int64(prefixCounts[node][letterIndex - 1])
    answer += int64(terminalCounts[node])
    let nextNode = childNodes[node][letterIndex]
    if nextNode == -1:
      alive = false
      break
    node = int(nextNode)
    scanPos += 1
  if alive:
    answer += int64(terminalCounts[node])
  appendOutput($answer)
  appendOutput("\n")
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    scanPos += 1

stdout.write outputBuffer
outputBuffer.setLen 0
```

A missing child ends the walk because no longer word can match. The final terminal count covers exact equality. Any leftover query letters are skipped before the next query.

## Complexity

The table shows the work in each phase.

| phase | time | space |
|---|---|---|
| input read | one pass over the whole text | one input string |
| insert | total collection length | one node per distinct prefix |
| prefix table | 26 per node | 26 counts per node |
| queries | total query length | block buffer |

N is total collection length and Q is total query length.

| measure | Big O |
|---|---|
| time | O(N + Q) |
| space | O(N) |

Scanning every collection string for every query would cost O(NQ). The trie shares prefixes and answers each query in one walk.
