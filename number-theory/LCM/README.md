# LCM — The Time of Day (SPOJ)

https://www.spoj.com/problems/LCM/

## Problem

You have $N$ clock pointers with periods $1, 2, \dots, N$ seconds.
A day ends at the first second when all chosen pointers return to their start marks, which is their least common multiple (LCM).
Count the non-empty subsets of pointers whose LCM is at least $M$.

Input starts with the test case count $T$.
Each case has one line with integers $N$ and $M$.
Output `Case #k: answer` on one line per case, numbered from 1.

This table lists the stated bounds and judge limits.

| Item | Value |
| --- | --- |
| Pointer count $N$ | $1 \le N \le 40$ |
| Lower bound $M$ | $1 \le M \le 2^{63} - 1$ |
| Output subset count | $0 \le \text{answer} \le 2^{40} - 1$ |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |

The empty subset is excluded because $N = 10, M = 1$ returns $2^{10} - 1 = 1023$.

Sample input:

```
3
5 5
10 1
10 128
```

Sample output:

```
Case #1: 22
Case #2: 1023
Case #3: 586
```

## Idea

Think of each pointer's period as a recipe card listing its highest prime powers.
Instead of checking all $2^{40}$ subsets, group subsets that share the exact same LCM recipe.
Every subset of $\{1, \dots, 40\}$ produces one of only $36{,}864$ distinct LCM values.

Dynamic programming (DP) builds the exact subset count for every LCM value across $N = 1 \dots 40$ once.
Each query runs a binary search over the sorted LCM list for that $N$ and reads its suffix sum.
Enumerating subsets directly takes $O(2^N)$ steps per case, which explodes past $10^{12}$ operations at $N = 40$.

Precompute once, then answer each query in at most 16 comparisons.

## Why It Works

1. The LCM of a subset equals the product of the maximum exponent of each prime across its members.
2. Among integers in $\{1, \dots, 40\}$, only three primes reach exponent 2 or higher: $2^5 = 32$, $3^3 = 27$, and $5^2 = 25$.
3. The remaining nine primes ($7, 11, 13, 17, 19, 23, 29, 31, 37$) appear at most once in any period.
4. Multiplying the exponent choices gives $6 \times 4 \times 3 \times 2^9 = 36{,}864$ total states.
5. The largest LCM is $5{,}342{,}931{,}457{,}063{,}200$, which fits inside signed 64-bit integers.
6. Removing the empty subset means subtracting 1 from the `lcm = 1` state (index 0) before computing suffix sums.

Each row below maps one part of the LCM state encoding.

| Term | Values | Count |
| --- | --- | --- |
| Exponent of $2$ | $0 \dots 5$ | $6$ |
| Exponent of $3$ | $0 \dots 3$ | $4$ |
| Exponent of $5$ | $0 \dots 2$ | $3$ |
| Mask of primes $7 \dots 37$ | $9$-bit integer | $512$ |
| Combined `stateId` | `(smallIndex shl 9) or mask` | $36{,}864$ |

Combining small prime exponents with a 9-bit mask removes hash maps and keeps every DP state in a flat array.

The table below shows the generated distribution and suffix sums for $N = 5$.

| LCM value | Exact subsets | Suffix sum ($\ge \text{LCM}$) |
| --- | --- | --- |
| 1 | 1 | 31 |
| 2 | 2 | 30 |
| 3 | 2 | 28 |
| 4 | 4 | 26 |
| 5 | 2 | 22 |
| 6 | 2 | 20 |
| 10 | 2 | 18 |
| 12 | 4 | 16 |
| 15 | 2 | 12 |
| 20 | 4 | 10 |
| 30 | 2 | 6 |
| 60 | 4 | 4 |

For query $N = 5, M = 5$, the first LCM value at least 5 is 5, giving suffix sum 22.

Because $M \le 2^{63} - 1$ fits inside `int64`, the scanner reads $M$ without overflow.
Any $M$ above `maxLcmForN[pointerCount]` returns 0 immediately before binary search runs.

## Code

Mixed-radix constants define the flat $36{,}864$-state space and bulk I/O limits.

```nim
const
  maxPointerCount = 40
  radixTwo = 6
  radixThree = 4
  radixFive = 3
  smallStateCount = radixTwo * radixThree * radixFive
  largePrimeCount = 9
  largeStateCount = 1 shl largePrimeCount
  totalStateCount = smallStateCount * largeStateCount
  totalTableCapacity = 300000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  largePrimes: array[largePrimeCount, int64] = [
    7'i64, 11'i64, 13'i64, 17'i64, 19'i64, 23'i64, 29'i64, 31'i64, 37'i64
  ]
```

These constants eliminate magic numbers and size every array once.
`totalTableCapacity` holds all $293{,}613$ active entries across $N = 1 \dots 40$ with room to spare.

Bulk input loading and hand digit scanning avoid per-token heap allocations.

```nim
proc readAllInput(): string =
  result = ""
  var line = ""
  while readLine(stdin, line):
    result.add(line)
    result.add(' ')

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  var value = 0'i64
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10'i64 + int64(digit)
    inc(scanPos)
  return value
```

Appending a space after each line keeps tokens separate even across blank lines or missing final newlines.
`nextInt64` skips whitespace and parses up to $2^{63} - 1$ safely in one pass.

Iterative merge sort orders all $36{,}864$ state indices by their LCM value once before the DP starts.

```nim
proc sortStatesByLcm(stateLcm: seq[int64], sortedStates: var seq[int]) =
  let count = sortedStates.len
  var scratch = newSeq[int](count)
  var width = 1
  while width < count:
    var leftStart = 0
    while leftStart < count:
      let mid = min(leftStart + width, count)
      let rightEnd = min(leftStart + width + width, count)
      var leftIndex = leftStart
      var rightIndex = mid
      var writeIndex = leftStart
      while leftIndex < mid and rightIndex < rightEnd:
        if stateLcm[sortedStates[leftIndex]] <= stateLcm[sortedStates[rightIndex]]:
          scratch[writeIndex] = sortedStates[leftIndex]
          inc(leftIndex)
        else:
          scratch[writeIndex] = sortedStates[rightIndex]
          inc(rightIndex)
        inc(writeIndex)
      while leftIndex < mid:
        scratch[writeIndex] = sortedStates[leftIndex]
        inc(leftIndex)
        inc(writeIndex)
      while rightIndex < rightEnd:
        scratch[writeIndex] = sortedStates[rightIndex]
        inc(rightIndex)
        inc(writeIndex)
      leftStart = rightEnd
    swap(sortedStates, scratch)
    width = width + width
```

Sorting once outside the $N = 1 \dots 40$ loop avoids 40 separate sorts.
Using an iterative bottom-up merge keeps stack usage constant.

Each pointer value updates the small-exponent transition map and sweeps the flat DP array.

```nim
    for stateId in 0 ..< totalStateCount:
      nextCounts[stateId] = counts[stateId]

    for smallIndex in 0 ..< smallStateCount:
      let srcBase = smallIndex shl largePrimeCount
      let dstBase = smallNext[smallIndex] shl largePrimeCount
      for mask in 0 ..< largeStateCount:
        let ways = counts[srcBase or mask]
        if ways != 0'i64:
          let dstState = dstBase or (mask or itemMask)
          nextCounts[dstState] += ways

    swap(counts, nextCounts)
```

`smallNext[smallIndex]` maps old $(e_2, e_3, e_5)$ indices to the maximum with `pointerValue`.
Bitwise OR merges the 9 large-prime bits in one instruction.
Swapping `counts` and `nextCounts` takes $O(1)$ time with zero reallocation.

After each DP step, active entries are appended in sorted order and turned into suffix sums.

```nim
    let startPos = writePos
    for rank in 0 ..< totalStateCount:
      let stateId = sortedStates[rank]
      let rawWays = counts[stateId]
      let ways = if stateId == 0: rawWays - 1'i64 else: rawWays
      if ways > 0'i64:
        tableLcm[writePos] = stateLcm[stateId]
        tableSuffix[writePos] = ways
        inc(writePos)

    let length = writePos - startPos
    tableStart[pointerValue] = startPos
    tableLen[pointerValue] = length
    maxLcmForN[pointerValue] = tableLcm[writePos - 1]

    var idx = writePos - 2
    while idx >= startPos:
      tableSuffix[idx] += tableSuffix[idx + 1]
      dec(idx)
```

Subtracting `1'i64` at `stateId == 0` removes the empty subset for every $N$.
Sweeping `idx` downward fills `tableSuffix` so each entry stores the count for LCM values at least `tableLcm[idx]`.

Each query checks the maximum LCM bound and performs a lower-bound binary search.

```nim
proc countSubsets(
  pointerCount: int,
  targetLcm: int64,
  tableStart: array[maxPointerCount + 1, int],
  tableLen: array[maxPointerCount + 1, int],
  maxLcmForN: array[maxPointerCount + 1, int64],
  tableLcm: seq[int64],
  tableSuffix: seq[int64]
): int64 =
  if targetLcm > maxLcmForN[pointerCount]:
    return 0'i64
  var leftIndex = tableStart[pointerCount]
  var rightIndex = leftIndex + tableLen[pointerCount] - 1
  while leftIndex < rightIndex:
    let midIndex = leftIndex + ((rightIndex - leftIndex) shr 1)
    if tableLcm[midIndex] >= targetLcm:
      rightIndex = midIndex
    else:
      leftIndex = midIndex + 1
  return tableSuffix[leftIndex]
```

`leftIndex` moves upward until it lands on the first LCM value at least `targetLcm`.
The early return skips the search whenever `targetLcm` exceeds `maxLcmForN[pointerCount]`.

The main loop formats every answer into one buffered string and flushes every 256 KiB.

```nim
  var outputBuffer = ""
  for caseNumber in 1 .. caseCount:
    let pointerCount = int(nextInt64(inputData, scanPos))
    let targetLcm = nextInt64(inputData, scanPos)
    let answer = countSubsets(
      pointerCount,
      targetLcm,
      tableStart,
      tableLen,
      maxLcmForN,
      tableLcm,
      tableSuffix
    )
    outputBuffer.add("Case #")
    outputBuffer.add($caseNumber)
    outputBuffer.add(": ")
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Reusing `outputBuffer` with `setLen(0)` bounds memory and avoids per-line stream overhead.
The final flush writes any remaining bytes after the last case.

## Complexity

Here $S = 36{,}864$ is the state count and $K = 293{,}613$ counts active entries across $N = 1 \dots 40$.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Sort LCM states once | $O(S \log S)$ | $O(S)$ |
| DP transitions and suffix sums ($N = 1 \dots 40$) | $O(N_{\max} \cdot S)$ | $O(K)$ |
| Query loop ($T$ cases) | $O(T \log S)$ | $O(1)$ extra |
| Buffered I/O | $O(\text{bytes})$ | $O(\text{input} + 256\text{ KiB})$ |
| **Total** | **$O(S \log S + N_{\max} S + T \log S)$** | **$O(K + \text{input})$** |

The naive subset enumeration costs $O(T \cdot N \cdot 2^N)$, which is infeasible at $N = 40$.

Precomputation costs one fixed pass of $1.5 \times 10^6$ array steps, and every query finishes in $O(\log S)$ time.
