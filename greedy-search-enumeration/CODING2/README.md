# CODING2 — Coding (SPOJ)

<https://www.spoj.com/problems/CODING2/>

## Problem

Every symbol of an alphabet of 2 to the power N symbols gets its own binary word. No word may be a prefix of another word. Given a message of M symbols, find such a code for the whole alphabet that encodes the message in the fewest bits. In the sample table `0`, `10`, `110`, `111` is prefix-free, while `1`, `10`, `100`, `1000` is not. Every symbol needs a codeword, including symbols the message never uses, so an unused symbol still occupies a leaf of the code tree.

Each test case has two lines. The first line holds N and the message length M; the second line holds M symbol numbers. The line `0 0` ends the input. Print the minimum bit count for each test case on its own line.

| item | bound |
|---|---|
| alphabet parameter N | 1 to 15 |
| message length M | 1 to 1000000 |
| symbol value | 0 to 2 to the power N minus one |
| judge limit | 150 ms (page range 150 to 645 ms), 1536 MB |

The sample input:

```
2 16
0 0 0 0 1 1 1 1 0 0 0 0 2 2 3 3
0 0
```

The sample output:

```
28
```

## Idea

Give the shortest codeword to the most common symbol, like handing the shortest nickname to the person you call most. Huffman coding does exactly that: repeatedly merge the two lightest weights, and charge the sum of each merge to the total. The whole alphabet must be covered. One zero-weight leaf stands in for every symbol the message skips, at no cost. The answer is the total of the merges.

## Why It Works

1. A prefix-free code is a binary tree whose leaves are the 2 to the power N alphabet symbols.
2. The bit cost equals the sum of frequency times leaf depth.
3. Huffman's greedy merge of the two lightest weights gives optimal depths.
4. Merging two zero-weight leaves costs nothing and yields another weight zero, so all missing symbols collapse into a single zero leaf.
5. One used symbol sits at depth 1, because the alphabet has at least one other leaf.

| term | meaning |
|---|---|
| `symbolCounts` | occurrences of each symbol in the message |
| `visitStamp` | case number that marks which counts belong to the current case |
| `caseStamp` | number of the current test case |
| `heapValues` | active weights in the min-heap |
| `combinedWeight` | weight created by one merge |
| `totalBits` | sum of all merge weights |
| `usedSymbols` | symbols with positive frequency |

The heap holds one weight per used symbol, plus a single zero weight when at least one symbol is missing.

Script-generated trace for the sample:

```
quantity | value
symbol 0 count | 8
symbol 1 count | 4
symbol 2 count | 2
symbol 3 count | 2
first merge | 2 + 2 = 4
second merge | 4 + 4 = 8
third merge | 8 + 8 = 16
total bits | 4 + 8 + 16 = 28
```

The total matches the sample output.

A second trace shows the zero leaf at work. For N=2 with the message `0 0 0 1 1 2`, symbol 3 is missing:

```
quantity | value
symbol 0 count | 3
symbol 1 count | 2
symbol 2 count | 1
missing symbol weight | 0
first merge | 0 + 1 = 1
second merge | 1 + 2 = 3
third merge | 3 + 3 = 6
total bits | 1 + 3 + 6 = 10
```

Merging only the three used symbols would total 9, which is wrong because the fourth symbol has no leaf. The zero leaf costs nothing itself and corrects the depths.

## Code

**Bulk input and buffered output.** The whole stream is read once; answers are written in blocks.

```nim
const flushBlockBytes = 1 shl 17
const numberBase = 10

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
    value = value * numberBase + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner skips separators and line breaks.
The output buffer flushes at 128 KiB.
Both walk shared strings to keep allocations low.

**Binary min-heap.** A flat array keeps the two lightest weights at hand.

```nim
var heapValues = newSeq[int64]()

proc heapPush(value: int64) =
  heapValues.add value
  var childIndex = heapValues.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) div 2
    if heapValues[parentIndex] <= heapValues[childIndex]:
      break
    let heldValue = heapValues[parentIndex]
    heapValues[parentIndex] = heapValues[childIndex]
    heapValues[childIndex] = heldValue
    childIndex = parentIndex

proc heapPop(): int64 =
  result = heapValues[0]
  let lastValue = heapValues[heapValues.len - 1]
  heapValues.setLen(heapValues.len - 1)
  if heapValues.len > 0:
    heapValues[0] = lastValue
    var parentIndex = 0
    while true:
      let leftIndex = parentIndex * 2 + 1
      if leftIndex >= heapValues.len:
        break
      let rightIndex = leftIndex + 1
      var smallerIndex = leftIndex
      if rightIndex < heapValues.len and heapValues[rightIndex] < heapValues[leftIndex]:
        smallerIndex = rightIndex
      if heapValues[parentIndex] <= heapValues[smallerIndex]:
        break
      let heldValue = heapValues[parentIndex]
      heapValues[parentIndex] = heapValues[smallerIndex]
      heapValues[smallerIndex] = heldValue
      parentIndex = smallerIndex
```

Insertion sifts a new weight toward the root.
Removal moves the last weight down along the smaller child.
Each step touches one path of the heap.

**Counting and merging.** A case stamp marks fresh counts, then merges produce the bit total.

```nim
var visitStamp = newSeq[int](0)
var symbolCounts = newSeq[int](0)
var usedSymbols = newSeq[int](0)
var caseStamp = 0

while true:
  let alphabetBits = nextInt(inputData, scanPos)
  let messageLength = nextInt(inputData, scanPos)
  if alphabetBits == 0 and messageLength == 0:
    break
  let alphabetSize = 1 shl alphabetBits
  if visitStamp.len < alphabetSize:
    visitStamp.setLen(alphabetSize)
    symbolCounts.setLen(alphabetSize)
  caseStamp += 1
  usedSymbols.setLen 0
  for messageIndex in 0 .. messageLength - 1:
    let symbolValue = nextInt(inputData, scanPos)
    if visitStamp[symbolValue] != caseStamp:
      visitStamp[symbolValue] = caseStamp
      symbolCounts[symbolValue] = 0
      usedSymbols.add symbolValue
    symbolCounts[symbolValue] += 1
  heapValues.setLen 0
  for usedIndex in 0 .. usedSymbols.len - 1:
    heapPush(int64(symbolCounts[usedSymbols[usedIndex]]))
  if usedSymbols.len < alphabetSize:
    heapPush(0)
  var totalBits: int64 = 0
  while heapValues.len > 1:
    let firstWeight = heapPop()
    let secondWeight = heapPop()
    let combinedWeight = firstWeight + secondWeight
    totalBits += combinedWeight
    heapPush(combinedWeight)
  appendOutput($totalBits)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The stamp replaces clearing the whole count array per case.
The zero weight appears only when the message skips a symbol.
Every merge adds its combined weight to the total.

## Complexity

Counting reads the message once; merging shrinks the heap by one each round.

| phase | time | space |
|---|---|---|
| input read | one pass over message integers | one input string |
| frequency count | one touch per message symbol | array of alphabet size |
| Huffman merges | one heap pop and push per used symbol | heap of used weights |
| output | one line per test case | block buffer |

| measure | Big O |
|---|---|
| time per case | O(message length + distinct symbols log distinct symbols) |
| space per case | O(alphabet size) |

The zero collapse keeps the heap at the used symbols, so a message with one repeated symbol costs no more than the read itself. A full pass over all 2 to the power N weights would cost far more, even for a one-symbol message.
