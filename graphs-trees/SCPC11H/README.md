# SCPC11H — Dolls (SPOJ)

https://www.spoj.com/problems/SCPC11H/

## Problem

Given `N` three-dimensional dolls with integer width, length, and height, doll `i` fits inside doll `j` when all three dimensions are strictly smaller.
Each doll can hold at most one doll directly inside it without rotation, and we want the fewest outermost dolls.

Input contains multiple test cases and ends with a single line holding `0`.
Each case starts with `N`, followed by `N` lines giving `wi`, `li`, and `hi`.
Output one line per test case with the minimum number of outermost dolls.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Dolls per case `N` | 1 to 500 |
| Dimensions `wi, li, hi` | 1 to 10,000 |
| Test cases | Multiple, ended by `0` |
| Time limit | 1000 ms |
| Source limit | 50,000 bytes |
| Memory limit | 1536 MB |

Equal dimensions do not nest, so identical dolls always end up in separate chains.

Sample input:

```
3
5 4 8
27 10 10
100 32 523
3
1 2 1
2 1 1
1 1 2
4
1 1 1
2 3 2
3 2 2
4 4 4
0
```

Sample output:

```
1
3
2
```

## Idea

Finding the fewest outermost dolls works like coupling train cars into long trains.
Each valid fit links an inner doll (left side) to an outer doll (right side).
Every link lowers the count of outermost dolls by one.

We find the largest set of non-conflicting links using bitset-accelerated Hopcroft-Karp (layered breadth-first and depth-first bipartite matching).
Sorting lets each doll check only larger widths, and 64-bit word masks inspect 64 neighbors at once.

A naive search over all nesting chains explores an exponential number of partitions.
This method turns the problem into one small bipartite matching per test case, returning `N - matchedCount`.

## Why It Works

1. Strict comparison on `(width, length, height)` is asymmetric and transitive, so the fit graph is a directed acyclic graph (no cycles).
2. In any valid nesting, every doll fits directly inside at most one outer doll and holds at most one inner doll.
3. The set of direct links forms a matching in the bipartite graph between inner dolls `L` and outer dolls `R`.
4. Starting with `N` single-doll chains, each link merges two chains into one, so the number of outermost dolls equals `N - |M|`.
5. Minimizing outermost dolls is therefore identical to maximizing the matching size `|M|`.
6. Sorting dolls by width first skips every pair with equal width, keeping adjacency construction compact.
7. Packing each row into eight 64-bit integers (`bitWordCount = 8`) covers all 500 dolls inside fixed arrays with zero heap allocation per case.

This table defines the terms used in the matching step.

| Term | Meaning |
| --- | --- |
| `dollCount` | Number of dolls `N` in the current test case |
| `wordLimit` | Number of 64-bit words needed for `dollCount` bits |
| `adjBits[i]` | Bitset of dolls `j` that strictly contain doll `i` |
| `freeRight` | Bitset of outer dolls not yet paired in the matching |
| `liveMatchedRight` | Bitset of matched outer dolls reachable in the current shortest-path layers |
| `matchedCount` | Size of the current bipartite matching `|M|` |

Every phase finds a maximal set of shortest augmenting paths, so the matching size rises fast.

Take the third sample case with four dolls: `(1, 1, 1)`, `(2, 3, 2)`, `(3, 2, 2)`, and `(4, 4, 4)`.
After sorting, their direct strict-fit edges are listed below.

This table shows the sorted dolls and their outgoing fit edges.

| Index | Dimensions `(w, l, h)` | Fits inside indices |
| --- | --- | --- |
| 0 | `(1, 1, 1)` | 1, 2, 3 |
| 1 | `(2, 3, 2)` | 3 |
| 2 | `(3, 2, 2)` | 3 |
| 3 | `(4, 4, 4)` | none |

The greedy pass pairs `0 -> 1` and `2 -> 3`, reaching `matchedCount = 2`.
No augmenting path remains, so the fewest outermost dolls is `4 - 2 = 2`.

## Code

Fixed constants and arrays hold the full 500-doll graph without per-case allocations.

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxDolls = 500
  bitWordCount = 8
  fullWordMask = 0xFFFFFFFFFFFFFFFF'u64
  deBruijnMul = 0x022fdd63cc95386d'u64
  shellGaps = [301, 132, 57, 23, 10, 4, 1]
  deBruijnTable = [
    0, 1, 2, 53, 3, 7, 54, 27, 4, 38, 41, 8, 34, 55, 48, 28,
    62, 5, 39, 46, 44, 42, 22, 9, 24, 35, 59, 56, 49, 18, 29, 11,
    63, 52, 6, 26, 37, 40, 33, 47, 61, 45, 43, 21, 23, 58, 17, 10,
    51, 25, 36, 32, 60, 20, 57, 16, 50, 31, 19, 15, 30, 14, 13, 12
  ]
```

Eight 64-bit words hold 512 bits, covering `maxDolls = 500` in constant memory.
The De Bruijn table returns the index of an isolated lowest bit in constant time.

A hand integer scanner reads non-negative tokens from one buffered string in linear time.

```nim
proc nextInt(inputData: string; scanPos: var int; value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let currentChar = inputData[scanPos]
    if currentChar >= '0' and currentChar <= '9':
      break
    scanPos += 1
  if scanPos >= dataLen:
    return false
  var parsed = 0
  while scanPos < dataLen:
    let currentChar = inputData[scanPos]
    if currentChar < '0' or currentChar > '9':
      break
    parsed = parsed * 10 + (int(currentChar) - firstDigitValue)
    scanPos += 1
  value = parsed
  true
```

This avoids per-token string allocations and skips blank lines, tabs, and carriage returns.
Returning `false` at end of input guards against a missing terminator.

Shell sort orders `dolls` by `(width, length, height)` before building the adjacency bitsets.

```nim
proc sortDolls(dollCount: int) =
  for gap in shellGaps:
    if gap >= dollCount:
      continue
    var insertIdx = gap
    while insertIdx < dollCount:
      let keyDoll = dolls[insertIdx]
      var shiftIdx = insertIdx
      while shiftIdx >= gap and dollComesBefore(keyDoll, dolls[shiftIdx - gap]):
        dolls[shiftIdx] = dolls[shiftIdx - gap]
        shiftIdx -= gap
      dolls[shiftIdx] = keyDoll
      insertIdx += 1
```

The fixed gap sequence needs no recursion and runs quickly for `dollCount <= 500`.

The recursive depth-first step extends the matching along shortest layers from breadth-first search.

```nim
proc dfsAugment(leftIdx: int; wordLimit: int): bool =
  for wordIdx in 0 ..< wordLimit:
    let directCandidates = adjBits[leftIdx][wordIdx] and freeRight[wordIdx]
    if directCandidates != 0'u64:
      let isolatedBit = directCandidates and (0'u64 - directCandidates)
      let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
      freeRight[wordIdx] = freeRight[wordIdx] xor isolatedBit
      matchLeft[leftIdx] = int32(rightIdx)
      matchRight[rightIdx] = int32(leftIdx)
      distLeft[leftIdx] = -1
      return true
  let nextDist = distLeft[leftIdx] + 1
  for wordIdx in 0 ..< wordLimit:
    var candidates = adjBits[leftIdx][wordIdx] and liveMatchedRight[wordIdx]
    while candidates != 0'u64:
      let isolatedBit = candidates and (0'u64 - candidates)
      candidates = candidates xor isolatedBit
      let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
      let pairedLeft = int(matchRight[rightIdx])
      if distLeft[pairedLeft] == nextDist:
        if dfsAugment(pairedLeft, wordLimit):
          liveMatchedRight[wordIdx] = liveMatchedRight[wordIdx] xor isolatedBit
          matchLeft[leftIdx] = int32(rightIdx)
          matchRight[rightIdx] = int32(leftIdx)
          distLeft[leftIdx] = -1
          return true
        liveMatchedRight[wordIdx] = liveMatchedRight[wordIdx] xor isolatedBit
  distLeft[leftIdx] = -1
  false
```

Checking `freeRight` first grabs any direct unmatched neighbor in at most eight word operations.
Clearing dead vertices via `distLeft[leftIdx] = -1` stops each phase from revisiting failed paths.

The core solver builds the adjacency bitsets, runs a greedy match, and finishes with Hopcroft-Karp phases.

```nim
proc solveCase(dollCount: int): int =
  if dollCount <= 1:
    return dollCount
  sortDolls(dollCount)
  let wordLimit = (dollCount + 63) shr 6
  for wordIdx in 0 ..< wordLimit:
    allRightMask[wordIdx] = fullWordMask
  let tailBits = dollCount and 63
  if tailBits != 0:
    allRightMask[wordLimit - 1] = (1'u64 shl tailBits) - 1'u64
  for wordIdx in 0 ..< wordLimit:
    freeRight[wordIdx] = allRightMask[wordIdx]
  for leftIdx in 0 ..< dollCount:
    matchLeft[leftIdx] = -1
    matchRight[leftIdx] = -1
    for wordIdx in 0 ..< wordLimit:
      adjBits[leftIdx][wordIdx] = 0'u64
  for firstIdx in 0 ..< dollCount:
    let firstDoll = dolls[firstIdx]
    let firstWidth = firstDoll.width
    let firstLength = firstDoll.length
    let firstHeight = firstDoll.height
    var secondIdx = firstIdx + 1
    while secondIdx < dollCount and dolls[secondIdx].width == firstWidth:
      secondIdx += 1
    while secondIdx < dollCount:
      let secondDoll = dolls[secondIdx]
      if firstLength < secondDoll.length and firstHeight < secondDoll.height:
        let wordIdx = secondIdx shr 6
        adjBits[firstIdx][wordIdx] =
          adjBits[firstIdx][wordIdx] or (1'u64 shl (secondIdx and 63))
      secondIdx += 1
```

Checking `tailBits != 0` avoids shifting by 64 when `dollCount` is a multiple of 64.
Skipping equal-width dolls guarantees the strict width rule before testing length and height.

The driver reads stdin once into a buffer and flushes output in 256 KiB blocks.

```nim
  while nextInt(inputData, scanPos, dollCount):
    if dollCount == 0:
      break
    for dollIdx in 0 ..< dollCount:
      var widthVal = 0
      var lengthVal = 0
      var heightVal = 0
      discard nextInt(inputData, scanPos, widthVal)
      discard nextInt(inputData, scanPos, lengthVal)
      discard nextInt(inputData, scanPos, heightVal)
      dolls[dollIdx] = Doll(
        width: int32(widthVal),
        length: int32(lengthVal),
        height: int32(heightVal)
      )
    let outerCount = solveCase(dollCount)
    outputBuffer.add($outerCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Stopping on `dollCount == 0` ignores any trailing data after the terminator.
The final flush writes any remaining answers shorter than `flushBlockBytes`.

## Complexity

This table summarizes time and space cost per phase for `N` dolls and `E <= N(N - 1) / 2` fit edges.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Sort dolls by dimensions | `O(N^(4/3))` typical | `O(N)` |
| Build adjacency bitsets | `O(N^2)` | `O(N^2 / 64)` |
| Hopcroft-Karp matching | `O(E * sqrt(N))` | `O(N)` |
| Buffered output | `O(test cases)` | `O(1)` capped at 256 KiB |

With `N <= 500`, the graph occupies 32 kilobytes and finishes each case in well under one millisecond.
A naive recursive search over all chain partitions takes exponential time `O(2^N)` or worse.
Bitset Hopcroft-Karp keeps both memory and runtime tiny even across dozens of maximum-size test cases.
