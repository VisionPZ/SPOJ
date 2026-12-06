# WORDRING — Word Rings (SPOJ)

<https://www.spoj.com/problems/WORDRING/>

## Problem

A word ring chains words so each word's last two letters match the next word's first two letters. The last word closes the ring by matching the first word. Among all rings built from a subset of the given words, find the largest average word length.

Each word may appear at most once. A one-word ring counts when that word's first two letters equal its last two letters. A word needs two letters at each end, so a length-one word cannot join a ring.

The input is a sequence of blocks. Each block starts with n, then n lowercase words of at most 1000 letters. A final block with n = 0 ends the input.

| item | bound |
|---|---|
| n per block | 1 to 100000 |
| word length | 1 to 1000 |
| letter-pair vertices | 26 times 26 = 676 |
| time limit | 3000 ms |
| memory limit | 1536 MB |

For each block print the maximum average with exactly two decimals, or `No solution.` when no ring exists. The judge accepts an error up to 0.01.

Sample input:

```text
3
intercommunicational
alkylbenzenesulfonate
tetraiodophenolphthalein
0
```

Sample output:

```text
21.66
```

## Idea

Think of every two-letter pair as a station and every word as a one-way train whose travel time is its length. The best ring is the loop with the highest average travel time per train.

Encode a pair as a number from 0 to 675 and add an edge from a word's first pair to its last pair. The edge weight is the word length. A ring is a directed cycle, so the answer is the maximum cycle mean.

Karp's dynamic program finds that mean without listing cycles. Score rows hold the heaviest walk of each length ending at each used pair. For each pair, the smallest slope between the full-length score and an earlier score is that pair's cycle-mean bound. The largest bound over all pairs is the answer.

The work is O(U * E) per block, with U used pairs (at most 676) and E words. Enumerating rings is exponential.

## Why It Works

1. A word of length at least 2 is an edge from its first pair to its last pair, weighted by its length.
2. A length-one word has no two-letter endpoint, so it creates no edge and cannot affect the ring.
3. A word ring is exactly a directed cycle, and its average is total weight divided by edge count.
4. `scores` holds the heaviest walk of exactly k edges ending at each used pair; row 0 is zero at every pair.
5. With U used pairs, any U-edge walk ending at a pair contains a cycle on the way to that pair.
6. Karp's slope divides the U-step score minus an earlier score by the missing length. The minimum over earlier lengths is the tightest bound for that pair.
7. Taking the maximum of those bounds over all pairs gives the maximum cycle mean.
8. If no pair has a U-step walk, the block has no cycle, so the answer is `No solution.`

Terms:

| term | meaning |
|---|---|
| `usedVertexCount` | distinct letter pairs in the block, at most 676 |
| `scores` | best walk weight for every length and endpoint |
| `candidateAverage` | long score minus short score, divided by the length gap |

The sample trace from gen.py:

```text
in->al length 20
al->te length 21
te->in length 24
cycle total 65 over 3 words -> 21.666666
```

The loop closes after three words, so 65 divided by 3 prints as 21.66. A block holding only the word `a` has no edge, so it prints `No solution.`

## Code

**Input, scanner and output.** The stream is read once and integers are scanned by hand.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const letterOffset = 97
const alphabetSize = 26
const vertexCount = alphabetSize * alphabetSize
const unreachableScore = -1 shl 50
const hugeAnswer = 1e50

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc letterCode(letter: char): int =
  return int(letter) - letterOffset

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendAverage(average: float) =
  let scaledValue = int64(average * 100.0 + 1e-4)
  let wholePart = scaledValue div 100
  let fractionPart = scaledValue mod 100
  if fractionPart < 10:
    appendOutput($wholePart & ".0" & $fractionPart)
  else:
    appendOutput($wholePart & "." & $fractionPart)
```

The output buffer flushes at 128 KiB. The average is scaled by 100 and truncated; a guard of `1e-4` only repairs float error at an exact cent.

**Edge reading and compact numbering.** Each word of length at least 2 becomes one edge.

```nim
var compactIndex = newSeq[int](vertexCount)
var compactStamp = newSeq[int](vertexCount)
var blockStamp = 0
var scores = newSeq[int]((vertexCount + 1) * vertexCount)

while true:
  let wordCount = nextInt(inputData, scanPos)
  if wordCount == 0:
    break
  blockStamp += 1
  var edgeFrom = newSeq[int](wordCount)
  var edgeTo = newSeq[int](wordCount)
  var edgeLength = newSeq[int](wordCount)
  var edgeCount = 0
  var usedVertexCount = 0
  for wordIndex in 0 .. wordCount - 1:
    while scanPos < inputData.len and inputData[scanPos] <= ' ':
      scanPos += 1
    let wordStart = scanPos
    while scanPos < inputData.len and inputData[scanPos] > ' ':
      scanPos += 1
    let currentLength = scanPos - wordStart
    if currentLength < 2:
      continue
    let sourceCode = letterCode(inputData[wordStart]) * alphabetSize +
      letterCode(inputData[wordStart + 1])
    let targetCode = letterCode(inputData[wordStart + currentLength - 2]) * alphabetSize +
      letterCode(inputData[wordStart + currentLength - 1])
    if compactStamp[sourceCode] != blockStamp:
      compactStamp[sourceCode] = blockStamp
      compactIndex[sourceCode] = usedVertexCount
      usedVertexCount += 1
    if compactStamp[targetCode] != blockStamp:
      compactStamp[targetCode] = blockStamp
      compactIndex[targetCode] = usedVertexCount
      usedVertexCount += 1
    edgeFrom[edgeCount] = compactIndex[sourceCode]
    edgeTo[edgeCount] = compactIndex[targetCode]
    edgeLength[edgeCount] = currentLength
    edgeCount += 1
```

A word shorter than two letters is dropped before it becomes an edge. The stamp arrays number only the pairs that occur, so a block with few pairs runs few DP rounds. The score table is allocated once and reused.

**Walk scores and cycle mean.** Each round extends every reachable walk by one edge.

```nim
  if usedVertexCount == 0:
    appendOutput("No solution.")
  else:
    for resetRow in 1 .. usedVertexCount:
      let resetOffset = resetRow * vertexCount
      for resetColumn in 0 .. usedVertexCount - 1:
        scores[resetOffset + resetColumn] = unreachableScore
    for pathLength in 1 .. usedVertexCount:
      let previousOffset = (pathLength - 1) * vertexCount
      let currentOffset = pathLength * vertexCount
      for edgeIndex in 0 .. edgeCount - 1:
        let sourceScore = scores[previousOffset + edgeFrom[edgeIndex]]
        if sourceScore > unreachableScore:
          let candidate = sourceScore + edgeLength[edgeIndex]
          let targetPosition = currentOffset + edgeTo[edgeIndex]
          if candidate > scores[targetPosition]:
            scores[targetPosition] = candidate
    var bestAverage = -hugeAnswer
    for targetVertex in 0 .. usedVertexCount - 1:
      let finalScore = scores[usedVertexCount * vertexCount + targetVertex]
      if finalScore == unreachableScore:
        continue
      var vertexBest = hugeAnswer
      for pathLength in 0 .. usedVertexCount - 1:
        let earlierScore = scores[pathLength * vertexCount + targetVertex]
        if earlierScore == unreachableScore:
          continue
        let candidateAverage = float(finalScore - earlierScore) /
          float(usedVertexCount - pathLength)
        if candidateAverage < vertexBest:
          vertexBest = candidateAverage
      if vertexBest > bestAverage:
        bestAverage = vertexBest
    if bestAverage <= -hugeAnswer / 2.0:
      appendOutput("No solution.")
    else:
      appendAverage(bestAverage)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Round zero starts every used pair at zero. Each round sweeps the edge list once and keeps the best walk per endpoint. The slope loop keeps the smallest candidate per pair; the outer loop keeps the largest.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over n words | one input string |
| edge build | one edge per word | three arrays of n integers |
| walk relaxation | U rounds over all edges | (U + 1) times 676 integers |
| slope extraction | U checks per used pair | none beyond the score table |

| measure | Big O |
|---|---|
| time | O(U * E) per block, U at most 676 |
| space | O(676 * U + n) |

The score table holds at most 457652 integers and is reused across blocks. Enumerating all rings is exponential, while the walk table is linear in word count. The fixed 26-letter alphabet keeps U at or below 676.
