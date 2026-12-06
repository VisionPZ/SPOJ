# SEQ5 — How many subsequences (SPOJ)

<https://www.spoj.com/problems/SEQ5/>

## Problem

A row of positive integers has many contiguous blocks. Count the blocks whose number of distinct values is at least `L` and at most `U`.

The first line holds `N`, `L`, and `U`. The next `N` lines each hold one positive integer. The output is one integer: the count of contiguous blocks with at least `L` and at most `U` distinct values.

The bounds from the statement:

| item | bound |
|---|---|
| length N | 1 to 1,048,576 (2 to the power 20) |
| bounds L and U | 1 ≤ L ≤ U ≤ N |
| item value | 1 to 4,294,967,295 (2 to the power 32 minus 1) |
| judge limit | 0.200 s to 2.5 s, 1536 MB |

Sample input:

```
4 1 2
231
19
7
19
```

Sample output:

```
8
```

## Idea

Slide a frame along the row and keep a tally of the values inside it, like crossing names off a list as the frame moves. For a fixed cap `K`, count every window with at most `K` distinct values in one pass.

The program computes `countAtMost(U) - countAtMost(L - 1)`. Each call grows a right end and shrinks a left end when the tally passes `K`. It then adds the number of valid left ends. The tally is a hash table from value to occurrence count.

Rescanning every window from scratch costs O(N squared) or worse and cannot finish at the largest bound. The two-pointer pass touches each position once per call, so two calls cost O(N) expected.

## Why It Works

1. Every contiguous block has one right end, so counting blocks by right end visits each block once.
2. With a fixed right end, the windows that stay within `K` distinct values form a prefix of left ends `0` through `leftIndex`.
3. When the tally passes `K`, moving `leftIndex` forward drops one value at a time until the window is valid again.
4. `leftIndex` never moves backward, so the inner removal loop runs at most `N` times per call.
5. `countAtMost(U) - countAtMost(L - 1)` removes the blocks with fewer than `L` distinct values and leaves exactly the blocks in `[L, U]`.

The main terms and formulas:

| term | meaning |
|---|---|
| `countAtMost(K)` | windows with at most `K` distinct values |
| `leftIndex` | first position of the current window |
| `distinctCount` | distinct values in the current window |
| `total` | running count for one call |
| `answer` | `countAtMost(U) - countAtMost(L - 1)` |

The table lists the only state that changes during a call.

For the sample, the call with cap 2 produces this trace:

| rightIndex | value | distinct | leftIndex | windows ending here | running total |
|---|---|---|---|---|---|
| 0 | 231 | 1 | 0 | 1 | 1 |
| 1 | 19 | 2 | 0 | 2 | 3 |
| 2 | 7 | 2 | 1 | 2 | 5 |
| 3 | 19 | 2 | 1 | 3 | 8 |

The call with cap 0 returns 0 because every window has at least one value. The answer is `8 - 0 = 8`. It matches the eight blocks counted by hand: `[231]`, `[19]`, `[7]`, `[19]`, `[231,19]`, `[19,7]`, `[7,19]`, and `[19,7,19]`.

## Code

**Input and scanner.** One block read gathers all bytes, and the parser walks digits into 64-bit integers without allocating tokens.

```nim
const inputBlockBytes = 1 shl 24
const hashMultiplier = 0x9E3779B97F4A7C15'u64

var inputData = newString(inputBlockBytes)
var inputLength = 0
while true:
  if inputLength == inputData.len:
    inputData.setLen(inputData.len * 2)
  let readCount = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount
inputData.setLen(inputLength)

var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var sign: int64 = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(ord(data[pos]) - 48)
    pos += 1
  return value * sign
```

The 16 MiB first block covers the largest legal input, and the loop grows it if needed.
Values are parsed as 64-bit signed integers so zero and full 32-bit unsigned values never overflow.

**Series.** The header and the row are parsed into one array.

```nim
let seriesLength = int(nextInt64(inputData, scanPos))
let lowerDistinct = int(nextInt64(inputData, scanPos))
let upperDistinct = int(nextInt64(inputData, scanPos))
var seriesValues = newSeq[int64](seriesLength)
for valueIndex in 0 .. seriesLength - 1:
  seriesValues[valueIndex] = nextInt64(inputData, scanPos)
```

`seriesLength` bounds every loop.
`seriesValues` holds the row once, so both calls reuse it.

**Window tally.** Open addressing with a per-call stamp maps each value to its count, and two pointers maintain one window.

```nim
var hashTableBits = 2
while (1 shl hashTableBits) < seriesLength * 2:
  hashTableBits += 1
let hashTableSize = 1 shl hashTableBits
let hashTableMask = hashTableSize - 1
let hashShift = 64 - hashTableBits

var tableKeys = newSeq[int64](hashTableSize)
var tableCounts = newSeq[int32](hashTableSize)
var tableStamps = newSeq[int32](hashTableSize)
var currentStamp: int32 = 0

proc countAtMost(values: seq[int64], limit: int): int64 =
  if limit <= 0 or values.len == 0:
    return 0
  if limit >= values.len:
    return int64(values.len) * int64(values.len + 1) div 2
  currentStamp += 1
  var leftIndex = 0
  var distinctCount = 0
  var total: int64 = 0
  for rightIndex in 0 ..< values.len:
    let value = values[rightIndex]
    var slot = int((cast[uint64](value) * hashMultiplier) shr hashShift)
    while true:
      if tableStamps[slot] != currentStamp:
        tableStamps[slot] = currentStamp
        tableKeys[slot] = value
        tableCounts[slot] = 1
        distinctCount += 1
        break
      if tableKeys[slot] == value:
        if tableCounts[slot] == 0:
          distinctCount += 1
        tableCounts[slot] += 1
        break
      slot = (slot + 1) and hashTableMask
    while distinctCount > limit:
      let oldValue = values[leftIndex]
      var oldSlot = int((cast[uint64](oldValue) * hashMultiplier) shr hashShift)
      while tableKeys[oldSlot] != oldValue:
        oldSlot = (oldSlot + 1) and hashTableMask
      tableCounts[oldSlot] -= 1
      if tableCounts[oldSlot] == 0:
        distinctCount -= 1
      leftIndex += 1
    total += int64(rightIndex - leftIndex + 1)
  return total
```

Incrementing `currentStamp` clears the table in O(1) and allows any integer key including zero without a sentinel collision.
A slot with count 0 keeps its key for the current call, so a value that leaves and returns is found again.
The table size is the smallest power of two at least `2 * N`.
`total` is `int64` because the answer can exceed 2 to the power 32.

**Answer.** Two calls and one write finish the program.

```nim
var answer: int64 = 0
if lowerDistinct <= upperDistinct:
  answer = countAtMost(seriesValues, upperDistinct) - countAtMost(seriesValues, lowerDistinct - 1)
stdout.write($answer)
stdout.write('\n')
```

The first call counts windows with at most `U` distinct values.
The second call removes windows with fewer than `L`.
The output is one line.

## Complexity

The two calls each scan the row once.

| phase | time | space |
|---|---|---|
| input read | O(N) | one input block plus one array of N integers |
| each `countAtMost` | O(N) expected | 2 to the power 21 key and count slots |
| output | O(1) | one line |

The hash probes are expected O(1) per position.

| measure | Big O |
|---|---|
| time | O(N) expected |
| space | O(N) |

The naive method rescans each window and costs O(N squared) or O(N cubed). That is far too slow at N equal to 1,048,576. The sliding window keeps one tally and moves each pointer forward only.
