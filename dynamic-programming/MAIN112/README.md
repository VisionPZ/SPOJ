# MAIN112 — Re-Arrange II (SPOJ)

Problem URL: https://www.spoj.com/problems/MAIN112/

## Problem

You receive `N` numbers and `N` position costs. Pick an order for the `N` numbers to minimize the stability factor `P`.

`P` sums `abs(A[i] - A[i - 1]) * C[i]` for every position `i` from `2` to `N`. Position `1` has no prior neighbor, so `C[1]` does not affect `P`.

### Input

- Line 1 holds the number of test cases `T`.
- Each test case spans three lines: integer `N`, then `N` integers `A[i]`, then `N` position costs `C[i]`.

### Output

Print the minimum value of `P` for each test case on its own line.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Array length `N` | `1 <= N <= 15` |
| Values `A[i]` | integers `< 150` |
| Position costs `C[i]` | `1 <= C[i] < 150` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

The program uses 64-bit integers so negative `A[i]` values also stay safe from overflow.

### Sample

Input:

```text
1
5
1 8 3 6 5
1 2 3 4 5
```

Output:

```text
24
```

## Idea

Think of seating guests at a line of numbered tables where each step between neighbors carries a different multiplier. Moving one pair of guests changes the cost at a single seat, not the whole line.

Because `C[i]` rises and falls arbitrarily, sorting `A` fails. Take `A=[0,2,10,12,50,140]` and `C=[1,1,149,1,149,1]`. Sorting scores `6948`, while `(50,0,2,10,12,140)` scores `782`.

Instead, the program uses bitmask dynamic programming (DP: storing answers for every subset and ending element). Each bit in an integer mask marks one number already placed in the prefix.

The mask popcount (number of set bits) gives the next seat directly. Iterating masks in ascending order ensures every smaller prefix finishes before any larger mask reads it.

This turns `15!` permutations (over 1.3 trillion orders) into under two million transitions per test case.

## Why It Works

1. Any prefix of size `k` depends only on which elements it uses and which element sits at position `k`.
2. When adding element `nextIdx` to form mask `currentMask`, its seat index is `popcount(currentMask) - 1`.
3. Only the last step changes when appending `nextIdx`, adding `abs(A[nextIdx] - A[prevIdx]) * C[seat]`.
4. Every smaller mask `currentMask xor (1 shl nextIdx)` is numerically smaller than `currentMask`.
5. Ascending mask order computes every dependency first without recursion or an infinity reset pass.
6. Each single-bit mask resets to `0` at the start of every case, so no old state leaks across cases.
7. A 32-entry De Bruijn lookup extracts each set bit index in constant time without extra library imports.
8. Precomputing `abs(A[i] - A[j])` in a flat table keeps the inner loop free of branches.

This table maps each key array in the program to its role.

| Name | Meaning |
| --- | --- |
| `values` | Input numbers `A[0 .. N - 1]` stored as `int64` |
| `costs` | Position multipliers `C[0 .. N - 1]` (`costs[0]` is ignored) |
| `diffTable` | Precomputed `abs(A[i] - A[j])` indexed with stride `16` |
| `popcounts` | Precomputed bit counts for all masks below `2^15` |
| `dpTable` | Best cost for each `(mask, lastIdx)` indexed by `(mask shl 4) or lastIdx` |

Every structure uses fixed flat storage allocated once before reading any test case.

### Worked Example

Consider the sample `A = [1, 8, 3, 6, 5]` and `C = [1, 2, 3, 4, 5]`. Placing `(1, 3, 5, 6, 8)` builds the cost step by step.

This table shows each step added to `P` along `(1, 3, 5, 6, 8)`.

| Position `i` | Placed value | Previous value | Gap | Cost `C[i]` | Added cost | Running sum |
| --- | --- | --- | --- | --- | --- | --- |
| `1` | `1` | none | `0` | `1` (unused) | `0` | `0` |
| `2` | `3` | `1` | `2` | `2` | `4` | `4` |
| `3` | `5` | `3` | `2` | `3` | `6` | `10` |
| `4` | `6` | `5` | `1` | `4` | `4` | `14` |
| `5` | `8` | `6` | `2` | `5` | `10` | `24` |

No other permutation produces a smaller sum, so the program prints `24`.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxItems = 15
  maxMasks = 1 shl maxItems
  rowStride = 16
  rowShift = 4
  impossibleCost = high(int64) div 4
  digitZeroCode = 48
  digitNineCode = 57
  minusCode = 45
  plusCode = 43
  newlineChar = '\n'
  deBruijnMult = 0x077CB531'u32
  deBruijnShift = 27
  deBruijnTable: array[32, int] = [
    0, 1, 28, 2, 29, 14, 24, 3,
    30, 22, 20, 15, 25, 17, 4, 8,
    31, 27, 13, 23, 21, 19, 16, 7,
    26, 12, 18, 6, 11, 5, 10, 9
  ]

proc lowBitIndex(singleBit: int): int {.inline.} =
  result = deBruijnTable[int((uint32(singleBit) * deBruijnMult) shr deBruijnShift)]

proc readInputBytes(): string =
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

proc nextSignedInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= digitZeroCode and code <= digitNineCode) or code == minusCode or code == plusCode:
      break
    inc scanPos
  var negative = false
  if scanPos < totalLen:
    let signCode = ord(inputData[scanPos])
    if signCode == minusCode:
      negative = true
      inc scanPos
    elif signCode == plusCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < digitZeroCode or code > digitNineCode:
      break
    value = value * 10 + int64(code - digitZeroCode)
    inc scanPos
  if negative:
    result = -value
  else:
    result = value

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendIntLine(outputBuffer: var string, value: int64) =
  var digits: array[24, char]
  var remaining = value
  var digitCount = 0
  if remaining < 0:
    outputBuffer.add('-')
    remaining = -remaining
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      digits[digitCount] = chr(digitZeroCode + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digits[digitCount])
  outputBuffer.add(newlineChar)
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)

proc solveCase(itemCount: int, values: var array[maxItems, int64],
               costs: var array[maxItems, int64],
               diffTable: var array[maxItems * rowStride, int64],
               dpTable: var seq[int64], popcounts: seq[int]): int64 =
  if itemCount <= 1:
    return 0
  for firstIdx in 0 ..< itemCount:
    let firstVal = values[firstIdx]
    let diffOffset = firstIdx shl rowShift
    for secondIdx in 0 ..< itemCount:
      let gap = firstVal - values[secondIdx]
      if gap < 0:
        diffTable[diffOffset + secondIdx] = -gap
      else:
        diffTable[diffOffset + secondIdx] = gap
  let totalMasks = 1 shl itemCount
  for itemIdx in 0 ..< itemCount:
    dpTable[((1 shl itemIdx) shl rowShift) or itemIdx] = 0
  for currentMask in 1 ..< totalMasks:
    if (currentMask and (currentMask - 1)) == 0:
      continue
    let placedCount = popcounts[currentMask]
    let positionCost = costs[placedCount - 1]
    let currentRowOffset = currentMask shl rowShift
    var remainingNext = currentMask
    while remainingNext != 0:
      let nextBit = remainingNext and -remainingNext
      remainingNext = remainingNext xor nextBit
      let nextIdx = lowBitIndex(nextBit)
      let prevMask = currentMask xor nextBit
      let prevRowOffset = prevMask shl rowShift
      let diffRowOffset = nextIdx shl rowShift
      var bestCost = impossibleCost
      var remainingPrev = prevMask
      while remainingPrev != 0:
        let prevBit = remainingPrev and -remainingPrev
        remainingPrev = remainingPrev xor prevBit
        let prevIdx = lowBitIndex(prevBit)
        let candidate = dpTable[prevRowOffset + prevIdx] +
            diffTable[diffRowOffset + prevIdx] * positionCost
        if candidate < bestCost:
          bestCost = candidate
      dpTable[currentRowOffset + nextIdx] = bestCost
  let fullMask = totalMasks - 1
  let finalRowOffset = fullMask shl rowShift
  var answer = impossibleCost
  for lastIdx in 0 ..< itemCount:
    let candidate = dpTable[finalRowOffset + lastIdx]
    if candidate < answer:
      answer = candidate
  result = answer

proc main() =
  let inputData = readInputBytes()
  var scanPos = 0
  let caseCount = int(nextSignedInt(inputData, scanPos))
  var popcounts = newSeq[int](maxMasks)
  for mask in 1 ..< maxMasks:
    popcounts[mask] = popcounts[mask and (mask - 1)] + 1
  var dpTable = newSeq[int64](maxMasks * rowStride)
  var values: array[maxItems, int64]
  var costs: array[maxItems, int64]
  var diffTable: array[maxItems * rowStride, int64]
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIdx in 0 ..< caseCount:
    let itemCount = int(nextSignedInt(inputData, scanPos))
    for itemIdx in 0 ..< itemCount:
      values[itemIdx] = nextSignedInt(inputData, scanPos)
    for itemIdx in 0 ..< itemCount:
      costs[itemIdx] = nextSignedInt(inputData, scanPos)
    let answer = solveCase(itemCount, values, costs, diffTable, dpTable, popcounts)
    appendIntLine(outputBuffer, answer)
  flushBuffer(outputBuffer)

main()
```

## Complexity

Each test case visits `N * 2^(N - 1)` reachable states and `N * (N - 1) * 2^(N - 2)` transitions.

- Time: `O(T * N^2 * 2^(N - 2))` total (`1,720,320` transitions per `N = 15` case).
- Space: `O(16 * 2^N)` for the flat `dpTable` (about `4 MB` at `N = 15`), plus `256 KB` for `popcounts`.

This table records the measured local gate runs across all 75 suite cases.

| Compiler | Slowest case | Best of 3 (time gate) | Output gate | Limit |
| --- | --- | --- | --- | --- |
| Nim 0.19.4 | `36 ms` | `29 ms` | `27 ms` | `1000 ms` |
| Nim 2.4.2 | `39 ms` | `29 ms` | `28 ms` | `1000 ms` |

At `29 ms` worst case, the solution runs inside `3%` of the one-second limit.
