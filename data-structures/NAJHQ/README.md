# NAJHQ — Hazzat's Query (SPOJ)

Problem URL: https://www.spoj.com/problems/NAJHQ/

## Problem

An array of length `N` uses 1-based indices and starts with every element equal to `c`.
The program processes `Q` queries that add or subtract on ranges, add or subtract at one index, reset one index, or print one value.

Input starts with `T`, the number of test cases.
Each test case starts with `N`, `Q`, and `c`, followed by `Q` query lines.
Query formats are `add u v k`, `minus u v k`, `addin u k`, `minusin u k`, `reset u k`, and `find u`.

For each case, output `Case #X` on its own line, using 1-based numbering.
Print one integer line for each `find u` query, and output one blank line between consecutive cases.

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Array size `N` | `1 <= N <= 10^5` |
| Queries per case `Q` | `1 <= Q <= 10^5` |
| Indices `u`, `v` | `1 <= u <= v <= N` |
| Values `c`, `k` | `0 <= c, k <= 10^9` |
| Output values | Signed 64-bit integers (can be negative) |
| Time limit | `0.400 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives two short test cases.

```text
2
10 3 3
find 4
add 3 7 3
find 5
10 10 3
find 4
add 3 7 2
find 6
minus 3 4 1
find 4
addin 4 5
find 4
minusin 4 2
find 4
find 10
```

The sample output prints one header per case and a blank line between them.

```text
Case #1
3
6

Case #2
3
5
4
9
7
3
```

## Idea

Tracking range updates works like marking only the start and end of a parade route instead of counting every house along the street.
A Fenwick tree (binary indexed tree for prefix sums) stores those range deltas, while a flat array `pointOffset` stores single-index adjustments.

Each range update touches two tree positions in `O(log N)` time, and each `find` reads one prefix sum plus `pointOffset[targetIdx]`.
Point updates (`addin`, `minusin`) run in `O(1)` time by changing `pointOffset[targetIdx]` directly.
A reset sets `pointOffset[targetIdx]` so the sum cancels the current range total and equals the new value.

Updating every element inside `[u, v]` directly takes `O(N * Q)` steps and times out at `10^5`.

## Why It Works

1. Every element value splits into three additive parts: `initialValue + fenwickSum(index) + pointOffset[index]`.
   Both `fenwick` and `pointOffset` start at zero for each test case.
2. Adding `delta` to `[leftIdx, rightIdx]` adds `+delta` at `leftIdx` and `-delta` at `rightIdx + 1` in `fenwick`.
   Any prefix sum up to `index` includes `+delta` if and only if `leftIdx <= index <= rightIdx`.
3. Subtracting `delta` on `[leftIdx, rightIdx]` runs the same difference update with `-delta` and `+delta`.
   If `rightIdx == arraySize`, the trailing subtraction at `rightIdx + 1` affects no valid index and is skipped.
4. Point additions (`addin`) and subtractions (`minusin`) modify only `pointOffset[targetIdx]`, leaving all other indices untouched.
5. Resetting `targetIdx` to `newValue` reads `prefixValue = fenwickSum(targetIdx)` and assigns `pointOffset[targetIdx] = newValue - initialValue - prefixValue`.
   The total at `targetIdx` immediately becomes `newValue`, while future range updates continue to apply on top of it.
6. Values stay within `[-10^14, 10^14 + 10^9]` because at most `10^5` updates add or subtract at most `10^9`.
   Signed 64-bit integers (`int64`) hold up to `9.22 * 10^18`, preventing overflow across every query.

This table maps each query command to its internal update rule.

| Command | Action | Cost |
| --- | --- | --- |
| `add u v k` | `fenwickAdd(u, +k)` and `fenwickAdd(v + 1, -k)` if `v < arraySize` | `O(log N)` |
| `minus u v k` | `fenwickAdd(u, -k)` and `fenwickAdd(v + 1, +k)` if `v < arraySize` | `O(log N)` |
| `addin u k` | `pointOffset[u] += k` | `O(1)` |
| `minusin u k` | `pointOffset[u] -= k` | `O(1)` |
| `reset u k` | `pointOffset[u] = k - initialValue - fenwickSum(u)` | `O(log N)` |
| `find u` | Output `initialValue + fenwickSum(u) + pointOffset[u]` | `O(log N)` |

Each query resolves in at most one prefix sum or two tree updates without touching unrelated indices.

This worked trace follows sample case 2 (`N = 10`, `c = 3`) plus one extra `reset 4 1` operation.

| Query | Internal update | `fenwickSum(u)` | Printed value |
| --- | --- | --- | --- |
| `find 4` | query index `4` | `0` | `3` |
| `add 3 7 2` | `fenwick[3]+=2`, `fenwick[8]-=2` | `-` | `-` |
| `find 6` | query index `6` | `2` | `5` |
| `minus 3 4 1` | `fenwick[3]-=1`, `fenwick[5]+=1` | `-` | `-` |
| `find 4` | query index `4` | `1` | `4` |
| `addin 4 5` | `pointOffset[4]=5` | `1` | `9` |
| `find 4` | query index `4` | `1` | `9` |
| `minusin 4 2` | `pointOffset[4]=3` | `1` | `7` |
| `find 4` | query index `4` | `1` | `7` |
| `reset 4 1` | `pointOffset[4]=-3` | `1` | `1` |
| `find 4` | query index `4` | `1` | `1` |
| `find 10` | query index `10` | `0` | `3` |

Notice how `reset 4 1` sets `pointOffset[4]` to `-3` so `3 + 1 + (-3) = 1` without touching `fenwick`.

## Code

Bulk input reads stdin in 1 MiB blocks so up to one million query lines parse with no heap allocation.

```nim
proc refillInput(): bool {.inline.} =
  if inputDone:
    return false
  inputLen = stdin.readBuffer(addr inputBuffer[0], inputBlockBytes)
  inputPos = 0
  if inputLen <= 0:
    inputDone = true
    return false
  return true
```

Once `readBuffer` returns `0`, `inputDone` prevents extra calls after EOF.
The scanner handles spaces, tabs, blank lines, and Windows carriage returns uniformly.

The command scanner identifies all six keywords from the first letter and token length alone.

```nim
proc nextCommand(): int {.inline.} =
  var byteVal = nextByte()
  while byteVal >= 0 and byteVal <= maxSpaceByte:
    byteVal = nextByte()
  if byteVal < 0:
    return 0
  let firstChar = byteVal
  var tokenLength = 1
  byteVal = nextByte()
  while byteVal > maxSpaceByte:
    inc(tokenLength)
    byteVal = nextByte()
  if firstChar == charA:
    if tokenLength == 3:
      return cmdAdd
    return cmdAddIn
  if firstChar == charM:
    if tokenLength == 5:
      return cmdMinus
    return cmdMinusIn
  if firstChar == charR:
    return cmdReset
  return cmdFind
```

Checking `tokenLength` separates `add` (3) from `addin` (5) and `minus` (5) from `minusin` (7) without string buffers.
Each call consumes one command token in `O(1)` time per byte.

Buffered output writes signed 64-bit answers into a fixed `262144`-byte block and flushes once full.

```nim
proc appendInt64Line(value: int64) {.inline.} =
  var magnitude: uint64
  if value < 0:
    appendChar('-')
    magnitude = 0'u64 - cast[uint64](value)
  else:
    magnitude = uint64(value)
  if magnitude == 0'u64:
    appendChar('0')
  else:
    var digitCount = 0
    while magnitude > 0'u64:
      digitStack[digitCount] = char(firstDigitValue + int(magnitude mod 10'u64))
      magnitude = magnitude div 10'u64
      inc(digitCount)
    while digitCount > 0:
      dec(digitCount)
      appendChar(digitStack[digitCount])
  appendChar('\n')
  if outputLen >= flushBlockBytes:
    flushOutput()
```

Converting negative values through `cast[uint64](value)` avoids overflow when negating large negative numbers.
The buffer carries 64 extra bytes past `flushBlockBytes`, so one formatted line always fits before flushing.

Two tiny Fenwick procedures maintain range differences over 1-based indices.

```nim
proc fenwickAdd(index: int, delta: int64, limitSize: int) {.inline.} =
  var pos = index
  while pos <= limitSize:
    fenwick[pos] = fenwick[pos] + delta
    pos = pos + (pos and (-pos))

proc fenwickSum(index: int): int64 {.inline.} =
  var pos = index
  var total = 0'i64
  while pos > 0:
    total = total + fenwick[pos]
    pos = pos - (pos and (-pos))
  return total
```

`pos and (-pos)` isolates the lowest set bit so each loop runs at most `ceil(log2(N))` steps.
At `N = 100000`, each call touches at most `17` array slots.

The main loop resets only the active prefix of both arrays per case and dispatches each query.

```nim
    let clearBytes = (arraySize + 2) * sizeof(int64)
    zeroMem(addr fenwick[0], clearBytes)
    zeroMem(addr pointOffset[0], clearBytes)
    appendCaseHeader(caseNumber)
    for _ in 0 ..< queryCount:
      let cmdCode = nextCommand()
      case cmdCode
      of cmdAdd:
        let leftIdx = int(nextInt64())
        let rightIdx = int(nextInt64())
        let delta = nextInt64()
        fenwickAdd(leftIdx, delta, arraySize)
        if rightIdx < arraySize:
          fenwickAdd(rightIdx + 1, -delta, arraySize)
      of cmdMinus:
        let leftIdx = int(nextInt64())
        let rightIdx = int(nextInt64())
        let delta = nextInt64()
        fenwickAdd(leftIdx, -delta, arraySize)
        if rightIdx < arraySize:
          fenwickAdd(rightIdx + 1, delta, arraySize)
      of cmdAddIn:
        let targetIdx = int(nextInt64())
        let delta = nextInt64()
        pointOffset[targetIdx] = pointOffset[targetIdx] + delta
      of cmdMinusIn:
        let targetIdx = int(nextInt64())
        let delta = nextInt64()
        pointOffset[targetIdx] = pointOffset[targetIdx] - delta
      of cmdReset:
        let targetIdx = int(nextInt64())
        let newValue = nextInt64()
        let prefixValue = fenwickSum(targetIdx)
        pointOffset[targetIdx] = newValue - initialValue - prefixValue
      of cmdFind:
        let targetIdx = int(nextInt64())
        let currentValue = initialValue + fenwickSum(targetIdx) + pointOffset[targetIdx]
        appendInt64Line(currentValue)
      else:
        discard
```

Clearing only `(arraySize + 2) * sizeof(int64)` bytes avoids wasting time on unused slots when `N` is small.
A final `flushOutput()` after the case loop writes any buffered bytes left below the flush threshold.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input and token scan | `O(L)` for `L` input bytes | `O(1)` (`1 MiB` buffer) |
| Per-case array clear | `O(N)` per case | `O(N)` (`fenwick`, `pointOffset`) |
| Range add or subtract | `O(log N)` per query | `O(1)` |
| Point add or subtract | `O(1)` per query | `O(1)` |
| Reset or find query | `O(log N)` per query | `O(1)` |
| Buffered output write | `O(Q)` per case | `O(1)` (`256 KiB` buffer) |
| Total | `O(L + sum(N + Q log N))` | `O(max N)` plus fixed IO buffers |

The naive loop takes `O(N * Q)` time per case, which reaches `10^10` steps for one maximum test case.
Splitting range deltas into a Fenwick tree and point edits into a flat offset array keeps both memory and runtime small.
