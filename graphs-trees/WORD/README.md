# WORD — Wordplay (SPOJ)

Problem URL: https://www.spoj.com/problems/WORD/

## Problem

You receive all `K`-letter substrings of an unknown word of length `N`, sorted in alphabetical order. Reconstruct the unique original word.

### Input

- Line 1 holds integers `N` and `K`.
- The next `N - K + 1` lines each hold one `K`-letter word of uppercase English letters, already sorted.

### Output

Print the original `N`-letter word followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Word length `N` | `3 <= N <= 100000` |
| Substring length `K` | `2 <= K <= 15`, `K < N` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All test data guarantees a unique solution.

### Sample

Input:

```text
6 3
ANA
ANA
BAN
NAN
```

Output:

```text
BANANA
```

## Idea

Imagine domino tiles where each tile connects its left half to its right half. Treat each `K`-letter word as a directed edge from its first `K - 1` letters to its last `K - 1` letters.

This graph is a De Bruijn graph (a directed graph of overlapping substrings). The original word is an Eulerian path (a walk that uses every edge once).

The program checks prefix order and runs iterative merge sort only if the input is out of order. It packs up to `14` bytes into two `int64` numbers, groups equal prefixes in one pass, and finds each suffix with binary search.

Then iterative Hierholzer's algorithm walks the graph with an explicit stack and records each vertex's last byte in reverse order. A naive backtracking search tries branching orders and blows up exponentially on repeated substrings.

One linear grouping pass, one binary search per edge, and one stack walk rebuild the word in milliseconds.

## Why It Works

1. Every `K`-letter word connects its `(K - 1)`-letter prefix `u` to its `(K - 1)`-letter suffix `v`.
2. Overlapping adjacent substrings share `K - 1` letters, so every valid word maps one-to-one to an Eulerian path.
3. Each edge `u -> v` contributes only the last byte of `v` after the start vertex supplies the first `K - 1` bytes.
4. At most one vertex has `outDegree == inDegree + 1` (the unique start). If every vertex is balanced, vertex `0` starts the circuit.
5. At most one vertex has zero outgoing edges (the sink), so every other suffix matches a sorted prefix vertex.
6. Packing `7` raw bytes per `int64` holds up to `14` bytes without overflow, alphabet assumptions, or hash collisions.
7. Strings longer than `14` bytes fall back to direct byte comparison, keeping the binary search exact for any `K`.
8. An explicit stack handles path depth up to `100000` without risking a call-stack overflow.

This table summarizes the key terms used in the algorithm.

| Term | Meaning |
| --- | --- |
| `edgeCount` | Number of input words, `N - K + 1` |
| `prefixLength` | Vertex string length, `K - 1` |
| `(highKey, lowKey)` | Exact 8-bit packed key split at `7` bytes |
| `adjCursor`, `adjEnd` | Unread slice of sorted edges leaving a vertex |
| `sinkVertex` | Single optional vertex with zero outgoing edges |

Every term maps directly to one flat array in the program.

### Worked Example

Consider the sample input `N = 6, K = 3` with sorted words `ANA, ANA, BAN, NAN`. Each vertex has length `prefixLength = 2`.

This table shows the distinct prefix vertices built in one pass over the sorted input.

| Vertex | Prefix | `adjCursor ..< adjEnd` | `outDegree` | `inDegree` | Last char |
| --- | --- | --- | --- | --- | --- |
| `0` | `AN` | `0 ..< 2` | `2` | `2` | `N` |
| `1` | `BA` | `2 ..< 3` | `1` | `0` | `A` |
| `2` | `NA` | `3 ..< 4` | `1` | `2` | `A` |

Every suffix matches one of these three vertices, so no sink vertex is needed.

The start vertex is `1` (`BA`) because `outDegree = 1 > inDegree = 0`. Walking with the stack yields the edge sequence:

`1 (BA) -> 0 (AN) -> 2 (NA) -> 0 (AN) -> 2 (NA)`

Popping dead-end vertices fills the last `4` characters from right to left: `N`, `A`, `N`, `A`. Prepending the start vertex `BA` produces `BANANA`.

## Code

Bulk input reads stdin once into a single string with a chunked buffer.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

It avoids per-line syscall overhead and keeps blank lines, tabs, and CRLF endings intact. Cost is linear in input bytes.

Hand scanners parse digits for `N` and `K` and record fixed-length word offsets without splitting tokens.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc nextWordStart(inputData: string, scanPos: var int, wordLength: int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  let startPos = scanPos
  scanPos = scanPos + wordLength
  result = startPos
```

Skipping non-digit bytes handles leading zeros and arbitrary separators around `N` and `K`. Total cost is `O(input bytes)`.

Byte packing maps each `(K - 1)`-byte string up to length `14` into two non-negative `int64` values.

```nim
proc packKey(inputData: string, startPos, keyLength: int, highKey, lowKey: var int64) =
  var firstPart: int64 = 0
  var secondPart: int64 = 0
  let firstLimit = if keyLength < splitKeyLength: keyLength else: splitKeyLength
  for offset in 0 ..< firstLimit:
    firstPart = (firstPart shl bitsPerByte) or int64(ord(inputData[startPos + offset]))
  for offset in firstLimit ..< keyLength:
    secondPart = (secondPart shl bitsPerByte) or int64(ord(inputData[startPos + offset]))
  highKey = firstPart
  lowKey = secondPart
```

Each half uses at most `56` bits, handling all byte values `0..255` without overflow. Cost is `O(K)` per call.

Slice comparison and iterative merge sort repair prefix order if any input arrives unsorted.

```nim
proc compareSlices(inputData: string, leftStart, rightStart, length: int): int =
  for offset in 0 ..< length:
    let leftByte = ord(inputData[leftStart + offset])
    let rightByte = ord(inputData[rightStart + offset])
    if leftByte != rightByte:
      return leftByte - rightByte
  result = 0

proc sortWordStarts(inputData: string, wordStarts: var seq[int],
                    edgeCount, prefixLength: int) =
  var scratch = newSeq[int](edgeCount)
  var width = 1
  while width < edgeCount:
    var leftBegin = 0
    while leftBegin < edgeCount:
      let midIndex = if leftBegin + width < edgeCount: leftBegin + width else: edgeCount
      let rightEnd = if leftBegin + width * 2 < edgeCount: leftBegin + width * 2 else: edgeCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if compareSlices(inputData, wordStarts[leftPos], wordStarts[rightPos], prefixLength) <= 0:
          scratch[writePos] = wordStarts[leftPos]
          inc leftPos
        else:
          scratch[writePos] = wordStarts[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratch[writePos] = wordStarts[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratch[writePos] = wordStarts[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for copyIndex in 0 ..< edgeCount:
      wordStarts[copyIndex] = scratch[copyIndex]
    width = width * 2
```

Bottom-up merging avoids recursion and preserves order on sorted input. Worst-case cost is `O(M K log M)`.

Binary search looks up each suffix in the sorted table of prefix vertices.

```nim
proc findVertexPacked(prefixHigh, prefixLow: seq[int64], vertexCount: int,
                      targetHigh, targetLow: int64): int =
  var leftIndex = 0
  var rightIndex = vertexCount - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let midHigh = prefixHigh[midIndex]
    if midHigh < targetHigh:
      leftIndex = midIndex + 1
    elif midHigh > targetHigh:
      rightIndex = midIndex - 1
    else:
      let midLow = prefixLow[midIndex]
      if midLow < targetLow:
        leftIndex = midIndex + 1
      elif midLow > targetLow:
        rightIndex = midIndex - 1
      else:
        return midIndex
  result = -1

proc findVertexRaw(inputData: string, vertexStartPos: seq[int],
                   vertexCount, targetPos, prefixLength: int): int =
  var leftIndex = 0
  var rightIndex = vertexCount - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let diff = compareSlices(inputData, vertexStartPos[midIndex], targetPos, prefixLength)
    if diff < 0:
      leftIndex = midIndex + 1
    elif diff > 0:
      rightIndex = midIndex - 1
    else:
      return midIndex
  result = -1
```

Both functions return `-1` only for the unique sink vertex with no outgoing edges. Cost is `O(log V)` for packed keys.

The driver groups sorted prefixes into contiguous edge ranges without an adjacency list.

```nim
  var prefixVertexCount = 0
  for edgeIndex in 0 ..< edgeCount:
    let startPos = wordStarts[edgeIndex]
    var isNewVertex = prefixVertexCount == 0
    var curHigh: int64 = 0
    var curLow: int64 = 0
    if usePacked:
      packKey(inputData, startPos, prefixLength, curHigh, curLow)
      if not isNewVertex:
        isNewVertex = curHigh != prefixHigh[prefixVertexCount - 1] or
                      curLow != prefixLow[prefixVertexCount - 1]
    elif not isNewVertex:
      isNewVertex = compareSlices(inputData, startPos, vertexStartPos[prefixVertexCount - 1], prefixLength) != 0
    if isNewVertex:
      if usePacked:
        prefixHigh[prefixVertexCount] = curHigh
        prefixLow[prefixVertexCount] = curLow
      adjCursor[prefixVertexCount] = edgeIndex
      adjEnd[prefixVertexCount] = edgeIndex + 1
      vertexStartPos[prefixVertexCount] = startPos
      vertexLastChar[prefixVertexCount] = inputData[startPos + prefixLength - 1]
      outDegree[prefixVertexCount] = 1
      inc prefixVertexCount
    else:
      let curVertex = prefixVertexCount - 1
      adjEnd[curVertex] = edgeIndex + 1
      inc outDegree[curVertex]
```

Duplicate words stay adjacent and extend `adjEnd` in place. Cost is `O(M K)` where `M = N - K + 1`.

Suffix resolution links every edge to its target vertex and records in-degrees.

```nim
  var edgeTarget = newSeq[int](edgeCount)
  var totalVertices = prefixVertexCount
  var sinkVertex = -1
  for edgeIndex in 0 ..< edgeCount:
    let suffixPos = wordStarts[edgeIndex] + 1
    var targetVertex: int
    if usePacked:
      var sufHigh: int64
      var sufLow: int64
      packKey(inputData, suffixPos, prefixLength, sufHigh, sufLow)
      targetVertex = findVertexPacked(prefixHigh, prefixLow, prefixVertexCount, sufHigh, sufLow)
    else:
      targetVertex = findVertexRaw(inputData, vertexStartPos, prefixVertexCount, suffixPos, prefixLength)
    if targetVertex < 0:
      if sinkVertex < 0:
        sinkVertex = totalVertices
        vertexStartPos[sinkVertex] = suffixPos
        vertexLastChar[sinkVertex] = inputData[suffixPos + prefixLength - 1]
        adjCursor[sinkVertex] = 0
        adjEnd[sinkVertex] = 0
        outDegree[sinkVertex] = 0
        inc totalVertices
      targetVertex = sinkVertex
    edgeTarget[edgeIndex] = targetVertex
    inc inDegree[targetVertex]
```

The first unmatched suffix allocates `sinkVertex` once and reuses it on parallel edges. Cost is `O(M (K + log V))`.

Iterative Hierholzer's algorithm builds the word backward on an explicit heap stack.

```nim
  var startVertex = 0
  for vertexIndex in 0 ..< totalVertices:
    if outDegree[vertexIndex] > inDegree[vertexIndex]:
      startVertex = vertexIndex
      break

  var nodeStack = newSeq[int](edgeCount + 2)
  var stackTop = 0
  nodeStack[stackTop] = startVertex
  inc stackTop

  var reconstructedWord = newString(totalLetters)
  var writeIndex = edgeCount - 1
  while stackTop > 0:
    let currentVertex = nodeStack[stackTop - 1]
    if adjCursor[currentVertex] < adjEnd[currentVertex]:
      let edgeIndex = adjCursor[currentVertex]
      adjCursor[currentVertex] = edgeIndex + 1
      nodeStack[stackTop] = edgeTarget[edgeIndex]
      inc stackTop
    else:
      dec stackTop
      if stackTop > 0:
        reconstructedWord[prefixLength + writeIndex] = vertexLastChar[currentVertex]
        dec writeIndex

  let startWordPos = vertexStartPos[startVertex]
  for offset in 0 ..< prefixLength:
    reconstructedWord[offset] = inputData[startWordPos + offset]
```

Each edge is pushed and popped once, writing its trailing byte to `reconstructedWord`. Cost is `O(M + V)`.

Output flushes in fixed `256 KiB` blocks with a final flush after the newline.

```nim
proc writeOutput(reconstructedWord: string, totalLetters: int) =
  var outputBuffer = newString(0)
  for pos in 0 ..< totalLetters:
    outputBuffer.add(reconstructedWord[pos])
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  outputBuffer.add('\n')
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
```

Block flushing caps output buffer memory while avoiding per-character writes. Cost is `O(N)`.

## Complexity

Let `M = N - K + 1` be the number of input words and `V <= M + 1` be the vertex count.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and scan | `O(M K)` | `O(M K)` |
| Order check (sort if needed) | `O(M K)` sorted, `O(M K log M)` unsorted | `O(M)` |
| Group sorted prefixes | `O(M K)` | `O(V)` |
| Resolve suffixes | `O(M (K + log V))` | `O(M)` |
| Iterative Hierholzer | `O(M + V)` | `O(M + N)` |
| Buffered output | `O(N)` | `O(N)` |
| Total | `O(M (K + log V))` sorted | `O(M K)` |

A naive backtracking search explores permutations of remaining edges and takes exponential time in the worst case.

The packed binary search plus flat-range Hierholzer walk handles `N = 100000, K = 15` in linear-logarithmic time with zero hash collisions.
