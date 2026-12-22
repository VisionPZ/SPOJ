# SCROLL — Spreadsheet scrolling (SPOJ)

<https://www.spoj.com/problems/SCROLL/>

## Problem

A spreadsheet has `N` rows, and a viewing window displays `K` consecutive rows at once, starting at rows `1` through `K`. You must read `M` target rows in order by sliding the window top from `i` to `j` at cost `|j - i|` per scroll. Find the minimum number of scrolls, then the minimum total scroll length for that scroll count.

The input begins with `T`, the number of test cases. Each case starts with `N`, `K`, and `M`, followed by `M` row numbers. Each output line prints two space-separated integers: minimum scrolls and minimum scroll length.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases (`T`) | `1 <= T <= 20` |
| Spreadsheet rows (`N`) | `1 <= N <= 10^8` |
| Window height (`K`) | `1 <= K <= 10^8` |
| Queries per case (`M`) | `0 <= M <= 50000` |
| Judge time limit | `1000 ms` |
| Source size limit | `50000 B` |

The large `N` and `M` bounds demand a linear streaming pass with 64-bit distance arithmetic.

The sample case:

```
2
20 10 2
10
20
20 10 2
10
7
```

```
1 10
0 0
```

## Idea

Imagine sliding a cardboard frame along a numbered wall so each requested number shows inside in order. A frame top `p` shows row `r` when `max(1, r - K + 1) <= p <= min(r, max(1, N - K + 1))`. Every row defines a legal interval of top positions.

A single-pass greedy interval intersection solves the task in `O(1)` time per row. Track the active intersection `[groupLeft, groupRight]`, starting with `[1, 1]`. When a row breaks the intersection, close the group, clamp `currentTop` to its nearest edge, add the shift, increment `scrollCount`, and restart.

Checking every window position in dynamic programming takes `O(M * N)` time, which exceeds the time limit. Tracking only the active interval endpoint bounds finishes in one linear scan.

## Why It Works

Two exchange arguments prove that both the scroll count and the total scroll length are optimal.

1. Grouping greedily left to right produces the smallest possible scroll count. Any valid solution that ends group `s` earlier can pull the next row back into group `s` whenever that row fits in the greedy group.
2. When pulling row `r` into group `s` forces `p_s` to move to the nearest endpoint of `I(r)`, that endpoint lies between the old `p_s` and `p_{s+1}`. The distance to `p_{s+1}` drops by the exact shift, while the triangle inequality caps the extra distance from `p_{s-1}` at that same shift.
3. With the greedy groups fixed, consecutive group intervals are strictly disjoint. Clamping `currentTop` to the nearest endpoint of `[groupLeft, groupRight]` never increases total distance, again by the triangle inequality.
4. When `K >= N`, `maxTop` clamps to `1`, so every row maps to `[1, 1]` and both outputs remain `0`.
5. Alternating between rows `1` and `10^8` with `K = 1` over `50000` queries reaches a scroll length near `5 * 10^12`, which fits inside `int64` and overflows 32-bit integers.

The main variables and formulas:

| Term | Meaning |
|---|---|
| `maxTop` | `max(1, rowCount - windowSize + 1)`, highest legal top row |
| `rangeLeft` | `max(1, targetRow - windowSize + 1)`, lowest top showing `targetRow` |
| `rangeRight` | `min(targetRow, maxTop)`, highest top showing `targetRow` |
| `groupLeft, groupRight` | active intersection of legal top intervals in the current group |
| `currentTop` | top row chosen after clamping into the previous closed group |
| `scrollLength` | accumulated `int64` sum of absolute shifts between chosen tops |

Every term updates with constant-time integer comparisons and zero heap allocations.

A script-traced worked example on `N = 100, K = 10` with rows `[15, 24, 16, 25, 1]`:

```
Start: maxTop=91, top=1, interval=[1, 1], scrolls=0, length=0
r1=15: valid=[6, 15] -> flush top 1->1 (+0), scroll #1, interval=[6, 15]
r2=24: valid=[15, 24] -> keep, interval=[15, 15]
r3=16: valid=[7, 16] -> keep, interval=[15, 15]
r4=25: valid=[16, 25] -> flush top 1->15 (+14), scroll #2, interval=[16, 25]
r5=1: valid=[1, 1] -> flush top 15->16 (+1), scroll #3, interval=[1, 1]
End: flush top 16->1 (+15) -> 3 30
```

Flushing each closed group onto its nearest endpoint yields `3` scrolls and total length `30`.

## Code

**Fast byte reader and integer scanner.** Reads stdin in `256 KiB` chunks and parses non-negative integers without allocating strings.

```nim
proc readNextByte(): int =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputChunk[0], inputChunkBytes)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = int(inputChunk[inputPos])
  inc inputPos

proc nextInt64(): int64 =
  var byteVal = readNextByte()
  while byteVal >= 0 and (byteVal < zeroDigitCode or byteVal > zeroDigitCode + 9):
    byteVal = readNextByte()
  var value: int64 = 0
  while byteVal >= zeroDigitCode and byteVal <= zeroDigitCode + 9:
    value = value * 10 + int64(byteVal - zeroDigitCode)
    byteVal = readNextByte()
  return value
```

The loop skips blank lines, tabs, and CRLF line endings while returning `int64` values directly. Checking `byteVal >= 0` stops cleanly at EOF even without a trailing newline. Parsing costs `O(1)` per input byte.

**Greedy interval intersection.** Streams all `queryCount` target rows per case while maintaining the active top-row interval and clamping on each flush.

```nim
    var maxTop = rowCount - windowSize + 1
    if maxTop < 1:
      maxTop = 1
    var scrollCount: int64 = 0
    var scrollLength: int64 = 0
    var currentTop: int64 = 1
    var groupLeft: int64 = 1
    var groupRight: int64 = 1
    for queryIndex in 0 ..< queryCount:
      let targetRow = nextInt64()
      var rangeLeft = targetRow - windowSize + 1
      if rangeLeft < 1:
        rangeLeft = 1
      var rangeRight = targetRow
      if rangeRight > maxTop:
        rangeRight = maxTop
      let nextLeft = if groupLeft > rangeLeft: groupLeft else: rangeLeft
      let nextRight = if groupRight < rangeRight: groupRight else: rangeRight
      if nextLeft <= nextRight:
        groupLeft = nextLeft
        groupRight = nextRight
      else:
        if currentTop < groupLeft:
          scrollLength += groupLeft - currentTop
          currentTop = groupLeft
        elif currentTop > groupRight:
          scrollLength += currentTop - groupRight
          currentTop = groupRight
        inc scrollCount
        groupLeft = rangeLeft
        groupRight = rangeRight
    if scrollCount > 0:
      if currentTop < groupLeft:
        scrollLength += groupLeft - currentTop
      elif currentTop > groupRight:
        scrollLength += currentTop - groupRight
```

Clamping `maxTop` and `rangeLeft` to `1` handles `K >= N` and rows near row `1`. Every row runs at most two comparisons and one optional clamp in `O(1)` time. The final `if scrollCount > 0` block closes the last group after the loop ends.

**Buffered output writer.** Appends each case answer to a reusable buffer and writes in `256 KiB` blocks with a final flush.

```nim
    outputBuffer.add($scrollCount)
    outputBuffer.add(' ')
    outputBuffer.add($scrollLength)
    outputBuffer.add('\n')
    if outputBuffer.len >= outputFlushBytes:
      flushOutput()
  flushOutput()
```

Reusing `outputBuffer` via `setLen(0)` avoids repeated allocations and per-line stream flushes. The final `flushOutput()` ensures short outputs still print. Output costs `O(1)` amortized per case.

## Complexity

One pass reads input bytes, updates the active interval per query, and buffers two integers per case.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `256 KiB` chunk buffer |
| Core scan | `O(M)` per test case | `O(1)` |
| Output write | `O(T)` | `256 KiB` output buffer |

Memory stays bounded by two fixed `256 KiB` buffers regardless of `N` or `M`.

The overall asymptotic bounds across `T` test cases:

| Measure | Big O |
|---|---|
| Time | `O(T * M)` |
| Space | `O(1)` extra |

State dynamic programming over all rows takes `O(T * M * N)` time and space, which fails on `N = 10^8`. One streaming interval pass solves the problem in linear time and constant memory.
