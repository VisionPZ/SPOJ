# CDGLF3 — Mr Phoenix And OR Operation (SPOJ)

Problem URL: https://www.spoj.com/problems/CDGLF3/

## Problem

Given a sequence of `n` non-negative integers, compute the bitwise OR of every contiguous subarray. Count how many distinct values appear among all those results.

Input starts with `T`, the number of test cases. Each test case gives `n` followed by `n` space-separated non-negative integers. Output one line per test case with the distinct count.

This table lists the statement bounds and judge limits for the problem.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | `1 <= T <= 50` |
| Array length (`n`) | `1 <= n <= 10^5` |
| Element value (`Ai`) | `0 <= Ai <= 10^6` |
| Time limit | `2000 ms` |
| Source limit | `50000 bytes` |

Every input value fits inside 20 bits because `10^6 < 2^20 = 1048576`.

Sample input:

```text
2

3

1 2 0

5 

0 1 2 0 4
```

Sample output:

```text
4
7
```

## Idea

Imagine walking backward from the end of a row and flipping light switches on as you pass each element. A switch that turns on never turns off again, so at most 20 new states appear for any ending position.

The algorithm keeps the distinct suffix OR values ending at the previous index in one short list (the suffix-OR list). For each new element, it combines that element with every value in the list, removes duplicates, and marks new results in a flat 20-bit bitset.

Each element updates at most 20 list entries, so the work per item is `O(B)` with `B = 20`. A naive double loop checks `O(n^2)` subarrays per case and exceeds the time limit when `n = 10^5`.

Tracking only distinct suffix OR values turns quadratic subarray scanning into linear bit work.

## Why It Works

1. Every bitwise OR result stays inside `[0, 2^20 - 1]` because each input integer uses at most 20 bits.
2. Extending a subarray leftward can only turn `0` bits into `1` bits, so the suffix-OR list contains strictly increasing bitmasks.
3. Because each step sets at least one new bit, the suffix-OR list holds at most 20 non-zero entries.
4. Once `prevOr or currentValue == prevOr`, the new element is already a subset of `prevOr` and every later entry in the list. Those remaining entries are already marked in the bitset, so the loop copies them without checking the bitset again.
5. Zero is the identity for bitwise OR, so the program records zero with a boolean flag and leaves the suffix-OR list unchanged.
6. Consecutive equal non-zero elements produce the same suffix-OR list, so repeated values are skipped directly.

The table below explains each term used in the update step.

| Term | Meaning |
| :--- | :--- |
| `B` | Bit width of input values (`20` for values up to `10^6`) |
| `orBuffers` | Two alternating arrays holding up to `24` distinct suffix OR values |
| `seenBits` | Flat bitset of `1 shl 14` 64-bit words covering `2^20` masks |
| `sawZero` | Boolean flag tracking whether `0` appeared as a subarray value |
| `prevValue` | Last non-zero element processed in the current test case |

Direct bitset lookup avoids hash collisions and fits inside 128 KiB of cache.

This trace follows the second sample sequence `[0, 1, 2, 0, 4]` step by step.

| `idx` | `value` | `prev_ors` | `next_ors` | `new_values` | `total` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `0` | `[]` | `[]` | `[0]` | `1` |
| `1` | `1` | `[]` | `[1]` | `[1]` | `2` |
| `2` | `2` | `[1]` | `[2, 3]` | `[2, 3]` | `4` |
| `3` | `0` | `[2, 3]` | `[2, 3]` | `[]` | `4` |
| `4` | `4` | `[2, 3]` | `[4, 6, 7]` | `[4, 6, 7]` | `7` |

The final set is `[0, 1, 2, 3, 4, 6, 7]`, which gives the sample count `7`.

## Code

Chunked input and buffered output constants and state:

```nim
const
  inputBlockBytes = 1 shl 18
  outputBlockBytes = 1 shl 18
  bitWordCount = 1 shl 14
  maxDistinctOrs = 24
  digitZeroCode = 48
  digitNineCode = 57

var
  inputBuffer = newString(inputBlockBytes)
  inputLength = 0
  inputPos = 0
  outputBuffer = newStringOfCap(outputBlockBytes)
  seenBits: array[bitWordCount, uint64]
  orBuffers: array[2, array[maxDistinctOrs, int32]]
```

Both buffers hold `262144` bytes and `seenBits` holds `16384` words (`128` KiB). Static global arrays prevent heap churn across test cases. Cost is `O(1)` per case.

Bulk reader and digit scanner:

```nim
proc refillInput(): bool =
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBlockBytes)
  inputPos = 0
  result = inputLength > 0

proc nextInt(): int32 =
  while true:
    if inputPos >= inputLength:
      if not refillInput():
        return 0
    let byteValue = int(inputBuffer[inputPos])
    if byteValue >= digitZeroCode and byteValue <= digitNineCode:
      break
    inputPos += 1
  var parsedValue: int32 = 0
  while true:
    let byteValue = int(inputBuffer[inputPos])
    if byteValue < digitZeroCode or byteValue > digitNineCode:
      break
    parsedValue = parsedValue * 10 + int32(byteValue - digitZeroCode)
    inputPos += 1
    if inputPos >= inputLength:
      if not refillInput():
        break
  result = parsedValue
```

`nextInt` reads at most `7` digits per number and refills cleanly across block boundaries. It skips spaces, tabs, blank lines, and carriage returns, and stops safely at EOF without a trailing newline. Cost is `O(1)` amortized per input byte.

Buffered line writer:

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(value: int32) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= outputBlockBytes:
    flushOutput()
```

Lines collect in `outputBuffer` and flush in `256` KiB blocks. Reusing the buffer with `setLen(0)` avoids extra allocations. Cost is `O(1)` per test case.

Flat 20-bit bitset marker:

```nim
proc markSeen(value: int32, distinctCount: var int32) =
  let wordIdx = int(value shr 6)
  let bitMask = 1'u64 shl (value and 63)
  let oldWord = seenBits[wordIdx]
  if (oldWord and bitMask) == 0'u64:
    seenBits[wordIdx] = oldWord or bitMask
    distinctCount += 1
```

`shr 6` selects the 64-bit word and `and 63` selects the bit inside it. Writing back only when the bit is zero avoids dirtying cache lines unnecessarily. Cost is `O(1)`.

Core suffix-OR transition loop:

```nim
proc countDistinctSubarrayOrs(elementCount: int): int32 =
  for wordIdx in 0 ..< bitWordCount:
    seenBits[wordIdx] = 0'u64
  var distinctCount: int32 = 0
  var activeBuf = 0
  var prevCount = 0
  var prevValue: int32 = -1
  var sawZero = false
  for elemIdx in 0 ..< elementCount:
    let currentValue = nextInt()
    if currentValue == 0:
      if not sawZero:
        sawZero = true
        distinctCount += 1
      continue
    if currentValue == prevValue:
      continue
    prevValue = currentValue
    let nextBuf = activeBuf xor 1
    var nextCount = 1
    orBuffers[nextBuf][0] = currentValue
    var lastOr = currentValue
    markSeen(currentValue, distinctCount)
    var prevIdx = 0
    while prevIdx < prevCount:
      let prevOr = orBuffers[activeBuf][prevIdx]
      let mergedOr = prevOr or currentValue
      if mergedOr == prevOr:
        while prevIdx < prevCount:
          let keptOr = orBuffers[activeBuf][prevIdx]
          if keptOr != lastOr:
            lastOr = keptOr
            orBuffers[nextBuf][nextCount] = keptOr
            nextCount += 1
          prevIdx += 1
        break
      if mergedOr != lastOr:
        lastOr = mergedOr
        orBuffers[nextBuf][nextCount] = mergedOr
        nextCount += 1
        markSeen(mergedOr, distinctCount)
      prevIdx += 1
    activeBuf = nextBuf
    prevCount = nextCount
  result = distinctCount
```

The outer loop runs `elementCount` times and the inner loop runs at most `20` times. Early exit on `mergedOr == prevOr` stops bitset lookups as soon as all remaining suffixes already contain `currentValue`. Alternating `activeBuf` and `nextBuf` avoids copying the list back.

Program driver:

```nim
proc solve() =
  let caseCount = int(nextInt())
  for caseIdx in 0 ..< caseCount:
    let elementCount = int(nextInt())
    appendLine(countDistinctSubarrayOrs(elementCount))
  flushOutput()

solve()
```

The driver reads `caseCount` cases, processes each array inline without storing it, and flushes remaining output once. Total driver overhead is `O(T)`.

## Complexity

This table summarizes time and space cost per phase across all `T` test cases, where `B = 20` and `V = 2^B`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `256 KiB` buffer |
| Bitset reset per case | `O(V / 64)` | `128 KiB` bitset |
| Suffix-OR updates | `O(B)` per element | `2 * 24` `int32` slots |
| Output buffering | `O(T)` | `256 KiB` buffer |
| Total | `O(T * (V / 64) + sum(n) * B)` | `O(V / 64)` |

Every input array streams directly into the update loop, so memory stays constant even at maximum `n`. A naive loop over all pairs `(l, r)` runs in `O(sum(n^2))` time and times out on large inputs.

The suffix-OR method cuts the work to a small constant per element while using well under 1 MiB of memory.
