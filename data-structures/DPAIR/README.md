# DPAIR — Counting d-pairs (SPOJ)

<https://www.spoj.com/problems/DPAIR/>

## Problem

You get a sequence of non-negative integers and a list of length ranges. Each query asks how many contiguous slices (subarrays) contain all distinct values and have a length inside that range.

Input starts with `itemCount`, then `itemCount` integers for `A`. Next comes `queryCount`, then `queryCount` lines with `minLen` and `maxLen`. Output prints one count per query: distinct slices `(i, j)` of length `minLen..maxLen`.

The table lists the bounds and judge limits.

| Item | Bound |
|---|---|
| Sequence length | `1 <= itemCount <= 800000` |
| Query count | `1 <= queryCount <= 200000` |
| Element values | `0 <= A[k] <= 1000000` |
| Query range | `1 <= minLen <= maxLen <= itemCount` |
| Judge limit | 100 ms, 1536 MB, 50000 B |

Every answer stays within signed 64-bit integer range because `itemCount * (itemCount + 1) / 2` reaches `320000400000`.

The sample input:

```
5
1 2 3 4 5
1
1 1
```

The sample output:

```
5
```

## Idea

Slide a ruler from left to right and note the longest clean strip ending at each spot. Every shorter strip inside that clean spot is clean too, so count how many spots reach each length and add them up once.

This uses a sliding window with a `lastSeen` table, one suffix sum, and one prefix sum. Each array element costs `O(1)` time, and each query answers in `O(1)` time by subtracting two prefix entries. Checking every slice per query takes `O(queryCount * itemCount^2)` time and fails badly on large inputs.

The takeaway: distinct-element counts depend only on slice length, so two linear passes answer every query in constant time.

## Why It Works

1. Track `windowStart`, the index immediately before the longest valid suffix ending at `rightIndex`.
2. When `elementValue` appeared earlier at `previousPos`, move `windowStart` forward only if `previousPos > windowStart`.
3. Never move `windowStart` backward, or an older duplicate inside the window gets ignored.
4. Set `spanLength = rightIndex - windowStart`. The distinct slices ending at `rightIndex` have exact lengths `1, 2, ..., spanLength`.
5. Record one hit in `lengthCounts[spanLength]`.
6. Sweep `lengthCounts` backward from `bestLength` down to `1`. The suffix sum counts how many endings achieve at least length `L`, which equals the total distinct slices of exact length `L`.
7. Sweep `lengthCounts` forward into `prefixTotals`, so `prefixTotals[L]` stores all distinct slices of length `1..L`.
8. Fill `prefixTotals[L] = runningTotal` for `L > bestLength`, since no distinct slice exceeds `bestLength`.
9. Answer each query `(minLen, maxLen)` with `prefixTotals[maxLen] - prefixTotals[minLen - 1]`.

The table defines each term used in the program.

| Term | Meaning |
|---|---|
| `lastSeen[v]` | most recent 1-based index of value `v`, or `0` if unseen |
| `windowStart` | 1-based index right before the active distinct window |
| `spanLength` | maximum distinct slice length ending at `rightIndex` |
| `bestLength` | largest `spanLength` seen across the whole sequence |
| `lengthCounts[L]` | first counts endings with max length `L`, then holds slices of exact length `L` |
| `prefixTotals[L]` | total distinct slices with length from `1` through `L` |

Using 1-based indices lets `0` act as the safe sentinel for unseen values, even when `A[1]` equals `0`.

Consider the trace on `A = [1, 2, 1, 3, 2]`.

| `rightIndex` | `A[rightIndex]` | `previousPos` | `windowStart` | `spanLength` | Valid slices ending here |
|---|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 1 | `[1]` |
| 2 | 2 | 0 | 0 | 2 | `[1, 2]`, `[2]` |
| 3 | 1 | 1 | 1 | 2 | `[2, 1]`, `[1]` |
| 4 | 3 | 0 | 1 | 3 | `[2, 1, 3]`, `[1, 3]`, `[3]` |
| 5 | 2 | 2 | 2 | 3 | `[1, 3, 2]`, `[3, 2]`, `[2]` |

Every valid slice of length `1` to `spanLength` appears once on its ending row.

Now compare the raw and accumulated length tables for that same array.

| Length `L` | Raw `lengthCounts[L]` | Suffix `lengthCounts[L]` | `prefixTotals[L]` |
|---|---|---|---|
| 1 | 1 | 5 | 5 |
| 2 | 2 | 4 | 9 |
| 3 | 2 | 2 | 11 |
| 4 | 0 | 0 | 11 |
| 5 | 0 | 0 | 11 |

Query `(2, 4)` returns `prefixTotals[4] - prefixTotals[1] = 11 - 5 = 6`.

## Code

**Fast input buffer.** Reads stdin in 256 KiB chunks and parses non-negative integers without allocating token strings.

```nim
proc nextChar(): char {.inline.} =
  if scanPos >= scanLimit:
    scanLimit = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
    scanPos = 0
    if scanLimit == 0:
      return nullChar
  let currentChar = inputBuffer[scanPos]
  inc scanPos
  return currentChar

proc nextInt(): int32 {.inline.} =
  var currentChar = nextChar()
  while currentChar != nullChar and (currentChar < '0' or currentChar > '9'):
    currentChar = nextChar()
  var parsedValue: int32 = 0
  while currentChar >= '0' and currentChar <= '9':
    parsedValue = parsedValue * 10 + int32(int(currentChar) - firstDigitValue)
    currentChar = nextChar()
  return parsedValue
```

Stopping on `nullChar` handles missing trailing newlines at EOF cleanly. Checking digit bounds skips spaces, tabs, blank lines, and carriage returns across chunk edges. Reading a huge string of leading zeros uses `O(1)` memory.

**Buffered decimal writer.** Formats 64-bit answers into a 256 KiB buffer and flushes in blocks.

```nim
proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeAnswer(answerValue: int64) {.inline.} =
  var remaining = answerValue
  if remaining == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
  else:
    var digitCount = 0
    while remaining > 0:
      digitBuffer[digitCount] = char(firstDigitValue + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputPos] = digitBuffer[digitCount]
      inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos
  if outputPos >= flushBlockBytes:
    flushOutput()
```

An explicit `outputGuardBytes` pad of 32 bytes keeps every 64-bit number inside bounds before the flush check. Each answer writes in `O(digits)` time with zero heap allocations.

**Window scan and prefix table.** Streams the sequence once, counts max-length endings, builds suffix and prefix sums, and answers queries.

```nim
proc solveProblem() =
  let itemCount = int(nextInt())
  var windowStart: int32 = 0
  var bestLength = 0
  for rightIndex in 1 .. itemCount:
    let elementValue = int(nextInt())
    let previousPos = lastSeen[elementValue]
    if previousPos > windowStart:
      windowStart = previousPos
    lastSeen[elementValue] = int32(rightIndex)
    let spanLength = rightIndex - int(windowStart)
    if spanLength > bestLength:
      bestLength = spanLength
    inc lengthCounts[spanLength]

  var activeCount: int32 = 0
  for spanLength in countdown(bestLength, 1):
    activeCount = activeCount + lengthCounts[spanLength]
    lengthCounts[spanLength] = activeCount

  var runningTotal: int64 = 0
  for spanLength in 1 .. bestLength:
    runningTotal = runningTotal + int64(lengthCounts[spanLength])
    prefixTotals[spanLength] = runningTotal

  for spanLength in bestLength + 1 .. itemCount:
    prefixTotals[spanLength] = runningTotal

  let queryCount = int(nextInt())
  for queryIndex in 1 .. queryCount:
    let minLen = int(nextInt())
    let maxLen = int(nextInt())
    writeAnswer(prefixTotals[maxLen] - prefixTotals[minLen - 1])
  flushOutput()
```

The `previousPos > windowStart` guard stops stale duplicates from moving the window left. Accumulating `runningTotal` in `int64` prevents 32-bit overflow when `itemCount` reaches `800000`. The final `flushOutput()` emits the last partial block.

## Complexity

Total runtime is `O(itemCount + queryCount)` and total memory is `O(maxValue + itemCount)` with flat static arrays.

The table summarizes each phase.

| Phase | Time | Space |
|---|---|---|
| Input scan and window pass | `O(itemCount)` | `O(maxValue + itemCount)` |
| Suffix sum over `lengthCounts` | `O(bestLength)` | `O(1)` extra |
| Prefix sum into `prefixTotals` | `O(itemCount)` | `O(itemCount)` |
| Query loop and buffered output | `O(queryCount)` | `O(flushBlockBytes)` |
| Total | `O(itemCount + queryCount)` | `O(maxValue + itemCount)` |

Flat `int32` and `int64` tables hold under 15 MB combined and need no hash maps or trees.

A brute-force scan costs `O(itemCount^2)` or `O(queryCount * itemCount)` with precomputed windows. Both miss the 100 ms limit.
