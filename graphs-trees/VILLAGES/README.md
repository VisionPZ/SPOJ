# VILLAGES — Villages by the River (SPOJ)

Problem URL: https://www.spoj.com/problems/VILLAGES/

## Problem

A river separates $N$ left-bank villages from $N$ right-bank villages, and $M$ direct ships connect opposite banks. Count how many ways pick two left villages and two right villages such that all four opposite-bank pairs share a ship.

The input gives `N` and `M` on the first line. The next `M` lines each give a left village index and a right village index from `1` to `N`. The output prints one integer, the total number of valid four-village sets, followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| :--- | :--- |
| Villages per side ($N$) | $1 \le N \le 1000$ |
| Ships ($M$) | $0 \le M \le N^2$ |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

At $N = 1000$ and $M = 10^6$, the answer reaches $249{,}500{,}250{,}000$, so the program uses 64-bit integers.

Sample input:

```text
3 5
1 1
1 2
1 3
2 2
2 3
```

Sample output:

```text
1
```

## Idea

Compare two attendance sheets (bitsets) to count the checkmarks both left villages share on the right bank. Once a pair of left villages has `sharedCount` common right neighbors, any two of those neighbors complete a valid four-village set.

The program stores each left village as a flat row of 64-bit words (16 words for 1000 right villages). It skips left villages with fewer than two distinct right neighbors, then intersects every remaining pair of rows with bitwise AND.

Each word intersection costs one AND and one parallel bit-count (SWAR popcount). Checking all four-village tuples directly would inspect $O(N^4)$ sets, which is far too slow at $N = 1000$. Packing 64 neighbors per word shrinks the pair scan by a factor of 64.

## Why It Works

1. A valid selection is uniquely determined by one unordered pair of left villages $(u_1, u_2)$ and one unordered pair of right villages $(v_1, v_2)$.
2. Both right villages must connect to both left villages, so $v_1$ and $v_2$ lie in the intersection of the neighbor sets of $u_1$ and $u_2$.
3. If that intersection contains `sharedCount` right villages, exactly $\binom{\text{sharedCount}}{2}$ right pairs work with $(u_1, u_2)$.
4. Summing $\binom{\text{sharedCount}}{2}$ over all unordered pairs $(u_1, u_2)$ counts every valid four-village set exactly once.
5. Storing edges as bits merges duplicate ship lines automatically because setting an existing `1` bit leaves the word unchanged.
6. A left village with degree `0` or `1` can never share two neighbors with another village, so skipping it loses zero answers.

This table defines each term in the counting formula.

| Term | Meaning |
| :--- | :--- |
| `wordCount` | Number of 64-bit words per left-village row, equal to $\lceil N / 64 \rceil$ |
| `activeRows` | Row offsets of left villages with at least two distinct right neighbors |
| `sharedCount` | Number of right villages connected to both chosen left villages |
| `totalWays` | Running sum of `sharedCount * (sharedCount - 1) div 2` as `int64` |

Since `sharedCount <= 1000`, the product `sharedCount * (sharedCount - 1)` is under $10^6$, and `totalWays` stays below $2.5 \times 10^{11}$.

Applying the program to the sample input (`3` villages per side, `5` ships) produces this trace.

| Left Village | Right Bitmask (3..1) | Distinct Degree | Kept in `activeRows` |
| :--- | :--- | :--- | :--- |
| 1 | `111` | 3 | yes |
| 2 | `110` | 2 | yes |
| 3 | `000` | 0 | no |

Only left pair `(1, 2)` remains, its intersection is `111 & 110 = 110` (`sharedCount = 2`), and $\binom{2}{2} = 1$.

## Code

Each block below is copied verbatim from `solution.nim`.

Bulk input and hand integer scanner avoid per-line syscalls and token allocations.

```nim
proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalLen = 0
  while true:
    let freeBytes = inputBuffer.len - totalLen
    if freeBytes < readChunkBytes:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalLen], readChunkBytes)
    if bytesRead <= 0:
      break
    totalLen += bytesRead
  inputBuffer.setLen(totalLen)
  result = inputBuffer

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value
```

The input loop doubles `inputBuffer` in $O(L)$ total time for $L$ input bytes. The scanner ignores blank lines, tabs, extra spaces, and missing trailing newlines because all village inputs are non-negative.

Branchless 64-bit population count tallies set bits inside each intersected word.

```nim
proc countSetBits(word: uint64): int {.inline.} =
  var bits = word
  bits = bits - ((bits shr 1) and pairMask)
  bits = (bits and nibbleMask) + ((bits shr 2) and nibbleMask)
  bits = (bits + (bits shr 4)) and byteMask
  result = int((bits * byteSumFactor) shr topByteShift)
```

Three masked fold steps sum bits within each byte, and multiplying by `byteSumFactor` adds all eight byte counts into the top byte. It relies on no compiler-specific intrinsics and runs in constant time per word.

The graph loader populates a flat bitset and filters out low-degree left rows.

```nim
  let wordCount = (villageCount + bitMask) shr wordShift
  for edgeIndex in 0 ..< shipCount:
    let leftZero = nextInt(inputData, scanPos) - 1
    let rightZero = nextInt(inputData, scanPos) - 1
    if leftZero >= 0 and leftZero < villageCount and rightZero >= 0 and rightZero < villageCount:
      let cellIndex = leftZero * wordCount + (rightZero shr wordShift)
      let prevWord = adjacency[cellIndex]
      let nextWord = prevWord or (1'u64 shl (rightZero and bitMask))
      if nextWord != prevWord:
        adjacency[cellIndex] = nextWord
        inc leftDegree[leftZero]

  var activeCount = 0
  for rowIndex in 0 ..< villageCount:
    if leftDegree[rowIndex] >= 2:
      activeRows[activeCount] = rowIndex * wordCount
      inc activeCount
```

Checking `nextWord != prevWord` keeps `leftDegree` equal to the distinct neighbor count even when input repeats a ship. Storing `rowIndex * wordCount` in `activeRows` avoids multiplying inside the hot inner loop.

The pair loop intersects active rows and accumulates combinations into `totalWays`.

```nim
  var totalWays: int64 = 0
  for firstPos in 0 ..< activeCount:
    let firstBase = activeRows[firstPos]
    for secondPos in (firstPos + 1) ..< activeCount:
      let secondBase = activeRows[secondPos]
      var sharedCount: int64 = 0
      for wordIndex in 0 ..< wordCount:
        sharedCount += countSetBits(adjacency[firstBase + wordIndex] and adjacency[secondBase + wordIndex])
      if sharedCount >= 2:
        totalWays += (sharedCount * (sharedCount - 1)) shr 1

  outputBuffer.add $totalWays
  outputBuffer.add '\n'
  flushOutput(outputBuffer, true)
```

Using `shr 1` divides the even product `sharedCount * (sharedCount - 1)` by two cleanly. Writing through `outputBuffer` and `flushOutput` keeps output buffered in one call.

## Complexity

Let $N$ be the village count per side, $M$ the ship count, and $W = \lceil N / 64 \rceil$ the words per row.

This table splits time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | $O(L + M)$ | $O(L)$ |
| Bitset build and filter | $O(M + N)$ | $O(N \cdot W)$ |
| Pair intersection | $O(N^2 \cdot W)$ | $O(1)$ |
| Total | $O(L + M + N^3 / 64)$ | $O(L + N^2 / 64)$ |

At $N = 1000$, the flat bitset holds 16,000 `uint64` values (128 KB) and the pair loop executes under $8 \times 10^6$ word operations. In contrast, checking all pairs of left and right villages directly takes $O(N^4)$ time (roughly $2.5 \times 10^{11}$ checks), which exceeds the time limit.
