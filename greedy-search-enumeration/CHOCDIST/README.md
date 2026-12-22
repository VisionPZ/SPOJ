# CHOCDIST — Chocolate distribution (SPOJ)

https://www.spoj.com/problems/CHOCDIST/

## Problem

Sum the square-cutting counts across all bars with length $i$ in $[M,N]$ and breadth $j$ in $[P,Q]$. Each step removes the largest possible square until the remainder is a square.

Input starts with test count $T$. Each following line contains four space-separated integers $M, N, P, Q$. Output prints one integer per test case on its own line.

This table lists the input bounds and judge limits for the task.

| Parameter | Value |
| --- | --- |
| Test cases $T$ | $\le 1000$ |
| Length bounds $M, N$ | $1 \le M \le N \le 10^8$ |
| Breadth bounds $P, Q$ | $1 \le P \le Q \le 1000$ |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source cap | 50000 bytes |

A bar of size $i \times j$ counts separately from a bar of size $j \times i$.

Sample input:

```text
2
1 2 1 2
3 4 4 5
```

Sample output:

```text
6
14
```

## Idea

Picture peeling square tiles off a strip of width $j$: every full segment of length $j$ repeats the same pattern with one extra tile.

Precompute the Euclidean step count $f(r,j)$ (squares from an $r\times j$ bar) and prefix sums for $1\le j\le1000$. Each query sums $\sum_{i=M}^{N} f(i,j)$ in $O(1)$ time as $G(j,N)-G(j,M-1)$. Simulating every bar directly reaches $10^{11}$ pairs per case and times out.

Precomputing the small breadth dimension turns each test case into at most 1000 constant-time lookups.

## Why It Works

1. Writing $i=q\cdot j+r$ ($q=\lfloor i/j\rfloor$, $0\le r<j$) removes $q$ squares of side $j$. That leaves an $r\times j$ rectangle, so $f(q\cdot j+r,j)=q+f(r,j)$ with $f(0,j)=0$.
2. When $r = 0$ and $q \ge 1$, the bar splits into $q$ squares of side $j$ with nothing left. The identity $f(q \cdot j, j) = q + 0$ still holds without a special branch.
3. For $0<r<j$, cutting $\lfloor j/r\rfloor$ squares of side $r$ leaves $(r,j\bmod r)$. Because $j\bmod r<r<j$, each table row builds from earlier rows in $O(1)$ per cell.
4. Prefix sum $G(j, X) = \sum_{i=1}^{X} f(i, j)$ splits into `fullBlocks` complete periods of length $j$ plus one tail containing remainders $0$ through `tailLen`.
5. Each complete period $q$ contributes $q \cdot j + \text{fullSum}$, and the tail contributes $\text{fullBlocks} \cdot (\text{tailLen} + 1) + \text{tailSum}$. Adding the arithmetic series over $q$ yields the closed form.
6. The largest possible answer ($M = 1, N = 10^8, P = 1, Q = 1000$) is $37{,}430{,}048{,}134{,}178{,}140$. Both the answer and every intermediate product fit in signed 64-bit integers (`int64`).

This table maps each term in `prefixSquares` to its exact meaning.

| Term | Formula | Meaning |
| --- | --- | --- |
| `fullBlocks` | $\lfloor X / j \rfloor$ | Number of complete blocks of length $j$ |
| `tailLen` | $X - \text{fullBlocks} \cdot j$ | Last remainder index in the partial block |
| `fullSum` | $\sum_{r=0}^{j-1} f(r, j)$ | Sum of remainder costs across one full block |
| `tailSum` | $\sum_{r=0}^{\text{tailLen}} f(r, j)$ | Sum of remainder costs across the partial block |
| `blockPairs` | $\text{fullBlocks} \cdot (\text{fullBlocks} - 1) / 2$ | Sum of block indices $0 + 1 + \dots + (\text{fullBlocks} - 1)$ |

Summing the three pieces gives $G(j, X) = j \cdot \text{blockPairs} + \text{fullBlocks} \cdot (\text{fullSum} + \text{tailLen} + 1) + \text{tailSum}$.

This worked trace checks the formula for breadth $j = 3$ with `prefixTable[3] = [0, 3, 6]` across lengths $i = 1 \dots 8$.

| $i$ | $q$ | $r$ | $f(r, 3)$ | $f(i, 3)$ | Running sum $G(3, i)$ |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 1 | 3 | 3 | 3 |
| 2 | 0 | 2 | 3 | 3 | 6 |
| 3 | 1 | 0 | 0 | 1 | 7 |
| 4 | 1 | 1 | 3 | 4 | 11 |
| 5 | 1 | 2 | 3 | 4 | 15 |
| 6 | 2 | 0 | 0 | 2 | 17 |
| 7 | 2 | 1 | 3 | 5 | 22 |
| 8 | 2 | 2 | 3 | 5 | 27 |

For $X = 2$, the formula gives $3 \cdot 0 + 0 \cdot (6 + 2 + 1) + 6 = 6$. For $X = 8$, it gives $3 \cdot 1 + 2 \cdot (6 + 2 + 1) + 6 = 27$. Subtracting yields $G(3, 8) - G(3, 2) = 21$, matching lengths $3 \dots 8$.

## Code

This block stores row offsets for the triangular lookup table and computes prefix sums of Euclidean step counts.

```nim
proc buildRowStarts(): array[maxBreadth + 1, int] =
  var offset = 0
  for breadth in 1 .. maxBreadth:
    result[breadth] = offset
    offset += breadth

proc buildPrefixTable(rowStarts: array[maxBreadth + 1, int]): seq[int32] =
  var stepTable = newSeq[int32](totalEntries)
  result = newSeq[int32](totalEntries)
  for breadth in 2 .. maxBreadth:
    let baseIdx = rowStarts[breadth]
    var runningSum: int32 = 0
    for remLen in 1 .. breadth - 1:
      let quotVal = breadth div remLen
      let nextRem = breadth - quotVal * remLen
      let countVal = int32(quotVal) + stepTable[rowStarts[remLen] + nextRem]
      stepTable[baseIdx + remLen] = countVal
      runningSum += countVal
      result[baseIdx + remLen] = runningSum
```

The nested loop visits `totalEntries - maxBreadth` pairs (499,500 steps). Keeping `stepTable` local frees its 2 MB before queries start. Computing `nextRem` from `quotVal` avoids a second division.

This block evaluates $G(j, X)$ in constant time for any breadth and length bound.

```nim
proc prefixSquares(breadth: int64, limitLen: int64, rowBase: int): int64 {.inline.} =
  let fullBlocks = limitLen div breadth
  let tailLen = limitLen - fullBlocks * breadth
  let fullSum = int64(prefixTable[rowBase + int(breadth) - 1])
  let tailSum = int64(prefixTable[rowBase + int(tailLen)])
  let blockPairs = (fullBlocks * (fullBlocks - 1)) div 2
  return breadth * blockPairs + fullBlocks * (fullSum + tailLen + 1) + tailSum
```

All arithmetic promotes to `int64` to prevent 32-bit overflow when `fullBlocks` reaches $10^8$. When `limitLen` is 0, `fullBlocks`, `tailLen`, `blockPairs`, and `tailSum` are all 0, returning 0 directly.

This block reads standard input in chunks and scans unsigned integers by index without splitting strings.

```nim
proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalLen = 0
  while true:
    let freeBytes = result.len - totalLen
    let gotBytes = stdin.readBuffer(addr result[totalLen], freeBytes)
    if gotBytes == 0:
      result.setLen(totalLen)
      return
    totalLen += gotBytes
    if totalLen == result.len:
      result.setLen(result.len * 2)

proc nextInt(inputData: string, scanPos: var int): int64 {.inline.} =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  return value
```

Skipping non-digits handles blank lines, tabs, spaces, and CRLF endings cleanly. That shortcut is safe because all inputs in the statement are positive integers.

This block processes all test cases and flushes output in buffered chunks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIdx in 0 .. caseCount - 1:
    let minLen = nextInt(inputData, scanPos)
    let maxLen = nextInt(inputData, scanPos)
    let minBreadth = int(nextInt(inputData, scanPos))
    let maxBreadthQuery = int(nextInt(inputData, scanPos))
    let prevLen = minLen - 1
    var totalChildren: int64 = 0
    for curBreadth in minBreadth .. maxBreadthQuery:
      let rowBase = rowStarts[curBreadth]
      let breadthVal = int64(curBreadth)
      totalChildren += prefixSquares(breadthVal, maxLen, rowBase) - prefixSquares(breadthVal, prevLen, rowBase)
    outputBuffer.add($totalChildren)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

The inner loop runs $Q - P + 1$ times (at most 1000). Buffering output up to `flushBlockBytes` (262,144 bytes) prevents per-line write overhead.

## Complexity

Let $B = \max Q \le 1000$ be the maximum breadth and $T \le 1000$ be the test count. This table summarizes time and space across each phase of the program.

| Phase | Time | Space |
| --- | --- | --- |
| Table precomputation | $O(B^2)$ | $O(B^2)$ (~2 MB kept) |
| Input read and scan | $O(\text{input bytes})$ | $O(\text{input bytes})$ |
| Query evaluation | $O(T \cdot B)$ | $O(1)$ |
| Output buffering | $O(\text{output bytes})$ | $O(\text{flushBlockBytes})$ |
| Total | $O(B^2 + T \cdot B)$ | $O(B^2)$ |

A naive loop evaluates $O(T \cdot N \cdot B)$ bars directly, reaching $10^{14}$ operations at maximum bounds. The prefix-table approach runs in at most $1.5 \times 10^6$ simple operations total.
