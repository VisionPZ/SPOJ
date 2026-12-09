# ADAJOBS — Ada and Jobs (SPOJ)

<https://www.spoj.com/problems/ADAJOBS/>

## Problem

A todo list accepts new job words and answers whether any stored job is a substring of a question word. Insertions affect only later questions.

The first line gives Q. Each later line holds a type 0 or 1 and one lowercase word. Type 0 inserts the word; type 1 prints YES or NO.

| item | bound |
|---|---|
| queries Q | 1 to 10 to the 6 |
| total word length | 2 times 10 to the 6 |
| word alphabet | lowercase letters |
| judge limit | 2000 ms, 1536 MB |

The total word length drives the design; each question needs one line of output.

Sample input:

```
12
0 cat
1 dogville
0 dog
1 dogville
1 gooutwithcat
1 gooutwithcrocodile
1 fancyconcatenation
0 crocodile
1 lacoste
1 gooutwithcrocodile
1 catalanreferendum
1 rocodile
```

Sample output:

```
NO
YES
YES
NO
YES
NO
YES
YES
NO
```

## Idea

Build one search graph for every stored job, like a phone book that follows a prefix letter by letter. The graph is a trie with fallback links (Aho-Corasick). Each node remembers the earliest moment its word was inserted, and that moment flows to every node that shares its suffix. A question word walks the graph once; the answer is YES when the walk touches a node whose word was stored before the question.

The cost is one automaton pass per character. Checking every stored job against every substring of every question would repeat that work for each pair.

## Why It Works

1. Every inserted job is a path from the trie root, so a job ends at one node.
2. The failure link of a node points at the longest proper suffix that is also a trie node.
3. A job is a substring of a question exactly when its node lies on the question's walk, at any position.
4. `ownInsertTime` records the earliest query index that inserted the word ending at that node.
5. `bestInsertTime` is the minimum over the node and its failure ancestors, so a match in the suffix chain is visible at the current node.
6. A question at index t sees only jobs inserted before t, so the test is `bestInsertTime[node] < t`.
7. A duplicate insertion keeps the earlier time, so the answer never changes.

| term | meaning |
|---|---|
| `transitions` | trie edges, later completed with failure links |
| `failure` | longest proper suffix link |
| `ownInsertTime` | earliest insertion of the word ending here |
| `bestInsertTime` | earliest insertion among this node and its failure ancestors |

The two time arrays turn a substring search into one array lookup per character.

A script trace of the first four sample queries:

| query | word | stored jobs before it | answer |
|---|---|---|---|
| insert | cat | none | none |
| ask | dogville | cat | NO |
| insert | dog | cat | none |
| ask | dogville | cat, dog | YES |

The YES appears only after dog is inserted, matching the sample output.

## Code

**Input and word scanner.** The reader loads the whole input once and records each word as a slice of it.

```nim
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

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
```

One read fills `inputData`. `wordStarts` and `wordLengths` point into it, so no word is copied.

**Trie build.** Every insertion query adds its characters as nodes.

```nim
var transitions = newSeq[array[alphabetSize, int32]](totalInsertedLength + 1)
for nodeIndex in 0 .. totalInsertedLength:
  for letterIndex in 0 .. alphabetSize - 1:
    transitions[nodeIndex][letterIndex] = noNode

var failure = newSeq[int32](totalInsertedLength + 1)
var ownInsertTime = newSeq[int32](totalInsertedLength + 1)
var bestInsertTime = newSeq[int32](totalInsertedLength + 1)
for nodeIndex in 0 .. totalInsertedLength:
  ownInsertTime[nodeIndex] = infiniteTime
  bestInsertTime[nodeIndex] = infiniteTime

var nodeCount = 1

for queryIndex in 0 .. queryCount - 1:
  if queryKinds[queryIndex] != 0:
    continue
  var node = 0
  let start = wordStarts[queryIndex]
  for offset in 0 .. wordLengths[queryIndex] - 1:
    let letter = int(inputData[start + offset]) - letterBase
    let nextNode = transitions[node][letter]
    if nextNode == noNode:
      transitions[node][letter] = int32(nodeCount)
      node = nodeCount
      nodeCount += 1
    else:
      node = int(nextNode)
  if int32(queryIndex) < ownInsertTime[node]:
    ownInsertTime[node] = int32(queryIndex)
```

`totalInsertedLength` bounds the node count, so every array is sized once. A repeated word ends at the same node and keeps the smaller time.

**Failure links.** A breadth-first pass sets each fallback and fills missing edges.

```nim
var queue = newSeq[int32](nodeCount)
var head = 0
var tail = 0
for letterIndex in 0 .. alphabetSize - 1:
  let child = transitions[0][letterIndex]
  if child == noNode:
    transitions[0][letterIndex] = 0
  else:
    failure[child] = 0
    queue[tail] = child
    tail += 1

while head < tail:
  let node = int(queue[head])
  head += 1
  let parent = int(failure[node])
  var best = ownInsertTime[node]
  if bestInsertTime[parent] < best:
    best = bestInsertTime[parent]
  bestInsertTime[node] = best
  for letterIndex in 0 .. alphabetSize - 1:
    let child = transitions[node][letterIndex]
    if child == noNode:
      transitions[node][letterIndex] = transitions[parent][letterIndex]
    else:
      failure[child] = transitions[parent][letterIndex]
      queue[tail] = child
      tail += 1
```

A parent leaves the queue before its children, so `bestInsertTime[parent]` is ready. Missing edges inherit the fallback edge, which makes every later walk one step per character.

**Question walk.** A question stops at the first node with an earlier insertion.

```nim
for queryIndex in 0 .. queryCount - 1:
  if queryKinds[queryIndex] != 1:
    continue
  var node = 0
  var found = false
  let start = wordStarts[queryIndex]
  let time = int32(queryIndex)
  for offset in 0 .. wordLengths[queryIndex] - 1:
    let letter = int(inputData[start + offset]) - letterBase
    node = int(transitions[node][letter])
    if bestInsertTime[node] < time:
      found = true
      break
  if found:
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")
```

The walk never backtracks. Answers go through the block buffer, never one write each.

## Complexity

Each character of input costs a constant number of array steps, and the automaton holds one node per inserted character.

| phase | time | space |
|---|---|---|
| input read | one pass over all words | one input buffer |
| trie build | one step per inserted character | 26 transitions per node |
| failure pass | 26 steps per node | two time arrays |
| questions | one step per question character | block buffer |
| output | one line per question | block buffer |

| measure | Big O |
|---|---|
| time | O(26 times inserted length plus total length) |
| space | O(26 times inserted length) |

The transition table is the price of the constant-time walk. A sparse trie would save memory but pay a link chase on every character.
