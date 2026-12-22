# SEQ7 — Yet Another Sequence Problem (SPOJ)

https://www.spoj.com/problems/SEQ7/

## Problem

An infinite non-decreasing sequence starts with `A[1] = 1` and `A[2] = 2`. Each positive integer `i` appears exactly `A[i]` times in a row. Given `t` queries `n` up to `10^13`, output the term `A[n]` for each query.

Input begins with the integer `t`. Each of the next `t` lines contains one positive integer `n`. Output prints `A[n]` on its own line for every query.

This table lists the stated constraints and judge limits.

| Item | Value |
| :--- | :--- |
| Query position `n` | `1 <= n <= 10^13` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The judge checks exact decimal output with one answer per line.

Sample input:

```
2
5
12
```

Sample output:

```
3
6
```

## Idea

Group consecutive numbers that share the same repeat count, like bundling boxes of identical size on a warehouse shelf. Each bundle has a repeat count `j` (how many times each value appears) and stores `A[j]` distinct values. Because `124,389` bundles already pass position `10^13`, precompute the bundle endpoints once and binary search each query in `O(log 124389)` time.

Building the sequence element by element needs `10^13` entries and runs out of both time and memory. Grouping by repeat count shrinks the table to a tiny fixed array and answers every query directly.

## Why It Works

1. The sequence is non-decreasing, so every integer `i` whose value `A[i]` equals `j` forms one contiguous range of integers.
2. By definition of the sequence, the number of integers `i` with `A[i] = j` is `A[j]`.
3. Define `cumulativeValues[j]` as the sum of `A[1]` through `A[j]`. It equals the largest integer `i` whose value `A[i]` is `j`.
4. Every integer `i` in `cumulativeValues[j - 1] + 1` through `cumulativeValues[j]` appears `j` times in `A`. Together they fill `j * A[j]` consecutive positions.
5. Define `cumulativePositions[j]` as the sum of `r * A[r]` for `r = 1` through `j`. It equals the last index `n` where `A[n]` lies in bundle `j`.
6. For any query `n`, binary search finds the smallest `j` with `cumulativePositions[j] >= n`. Inside bundle `j`, the zero-based offset `n - cumulativePositions[j - 1] - 1` divided by `j` gives which value in the bundle covers index `n`.

This table defines the terms used in the formula and code.

| Term | Meaning |
| :--- | :--- |
| `groupLength` (`j`) | Repeat count shared by every value in the bundle |
| `A[j]` (`valueIndex`) | Count of consecutive values inside bundle `j` |
| `cumulativeValues[j]` | Largest value belonging to bundle `j` |
| `cumulativePositions[j]` | Last sequence position covered by bundle `j` |
| `offsetInGroup` | Zero-based index inside bundle `j` |

Each value in bundle `j` spans `j` indices, so integer division maps the offset straight to the answer.

This script-generated table shows the first six bundles.

| `j` | `A[j]` | Values | Positions | `cumulativeValues[j]` | `cumulativePositions[j]` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | 1..1 | 1..1 | 1 | 1 |
| 2 | 2 | 2..3 | 2..5 | 3 | 5 |
| 3 | 2 | 4..5 | 6..11 | 5 | 11 |
| 4 | 3 | 6..8 | 12..23 | 8 | 23 |
| 5 | 3 | 9..11 | 24..38 | 11 | 38 |
| 6 | 4 | 12..15 | 39..62 | 15 | 62 |

For sample query `n = 5`, binary search picks `j = 2` with `cumulativePositions[1] = 1` and `cumulativeValues[1] = 1`. The offset is `5 - 1 - 1 = 3`, so `3 div 2 = 1`, giving `1 + 1 + 1 = 3`.

For sample query `n = 12`, binary search picks `j = 4` with `cumulativePositions[3] = 11` and `cumulativeValues[3] = 5`. The offset is `12 - 11 - 1 = 0`, so `0 div 4 = 0`, giving `5 + 1 + 0 = 6`.

Note the integer width guard: `cumulativePositions` and `queryPosition` use 64-bit signed integers because `10^13` exceeds 32-bit range. Values and `tableCount` stay below `1.31 * 10^8` and fit in 32-bit signed integers.

## Code

Bulk input reads stdin once into a single byte buffer to avoid per-line system calls.

```nim
proc readAllInput() =
  var loadedBytes = 0
  while true:
    inputData.setLen(loadedBytes + readChunkBytes)
    let bytesRead = readBuffer(stdin, addr inputData[loadedBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    loadedBytes += bytesRead
  inputData.setLen(loadedBytes)
```

- Reads `readChunkBytes` (`262144`) bytes per call until EOF returns `0`.
- Trims `inputData` to the exact loaded byte count.
- Runs in linear time proportional to input bytes.

The hand scanner skips whitespace and builds each non-negative 64-bit integer without allocating token strings.

```nim
proc nextInt64(buffer: string, scanPos: var int, hasValue: var bool): int64 =
  let bufferLen = buffer.len
  while scanPos < bufferLen:
    let charCode = int(buffer[scanPos])
    if charCode >= digitZeroCode and charCode <= digitNineCode:
      break
    inc scanPos
  if scanPos >= bufferLen:
    hasValue = false
    return 0
  hasValue = true
  var parsedValue = 0'i64
  while scanPos < bufferLen:
    let charCode = int(buffer[scanPos])
    if charCode < digitZeroCode or charCode > digitNineCode:
      break
    parsedValue = parsedValue * 10'i64 + int64(charCode - digitZeroCode)
    inc scanPos
  return parsedValue
```

- Uses `int(buffer[scanPos])` to extract ASCII digit values.
- Handles spaces, tabs, blank lines, CRLF endings, and missing final newlines.
- Sets `hasValue` to `false` at EOF so loops terminate safely.

Table construction computes `cumulativeValues` and `cumulativePositions` up to `maxQueryValue` (`10^13`) in one pass.

```nim
proc buildSequenceTables() =
  cumulativeValues[0] = 0'i32
  cumulativePositions[0] = 0'i64
  cumulativeValues[1] = 1'i32
  cumulativePositions[1] = 1'i64
  cumulativeValues[2] = 3'i32
  cumulativePositions[2] = 5'i64
  var groupLength = 2'i32
  var valueIndex = 2'i32
  while cumulativePositions[groupLength] < maxQueryValue:
    inc groupLength
    while cumulativeValues[valueIndex] < groupLength:
      inc valueIndex
    cumulativeValues[groupLength] = cumulativeValues[groupLength - 1] + valueIndex
    cumulativePositions[groupLength] = cumulativePositions[groupLength - 1] + int64(groupLength) * int64(valueIndex)
  tableCount = groupLength
```

- Advances `valueIndex` monotonically because `groupLength` grows by `1` each iteration.
- Casts both factors to `int64` before multiplying to prevent 32-bit overflow.
- Stops at `tableCount = 124389`, where `cumulativePositions[124389] = 10000023976079`.

Query resolution binary searches `cumulativePositions` and maps the offset inside the matched bundle to `A[n]`.

```nim
proc solveQuery(queryPosition: int64): int32 =
  var lowIndex = 1'i32
  var highIndex = tableCount
  while lowIndex < highIndex:
    let midIndex = (lowIndex + highIndex) shr 1
    if cumulativePositions[midIndex] < queryPosition:
      lowIndex = midIndex + 1'i32
    else:
      highIndex = midIndex
  let offsetInGroup = queryPosition - cumulativePositions[lowIndex - 1] - 1'i64
  return cumulativeValues[lowIndex - 1] + 1'i32 + int32(offsetInGroup div int64(lowIndex))
```

- Loop invariant keeps the answer bundle inside `[lowIndex, highIndex]`.
- Subtracts `1'i64` so `offsetInGroup` starts at `0` for the first position in the bundle.
- Finishes in at most `17` comparisons per query.

The driver loads input, builds tables once, buffers output in `256 KiB` chunks, and flushes the remainder at EOF.

```nim
proc main() =
  readAllInput()
  buildSequenceTables()
  var scanPos = 0
  var hasValue = false
  let testCount = nextInt64(inputData, scanPos, hasValue)
  if not hasValue:
    return
  var caseIndex = 0'i64
  while caseIndex < testCount:
    let queryPosition = nextInt64(inputData, scanPos, hasValue)
    if not hasValue:
      break
    let answerValue = solveQuery(queryPosition)
    outputBuffer.add $answerValue
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen(0)
    inc caseIndex
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
```

- Checks `hasValue` after reading `testCount` and before each query.
- Reuses `outputBuffer` via `setLen(0)` to avoid repeated heap churn.
- Flushes trailing bytes so small inputs still emit complete output.

## Complexity

Let `G` be the bundle count (`124,389` for `n <= 10^13`), `t` be the query count, and `B` be the total input bytes.

This table summarizes time and space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(B)` | `O(B)` |
| Table construction | `O(G)` | `O(G)` |
| Query loop (`t` queries) | `O(t log G)` | `O(1)` extra |
| Buffered output | `O(t log n)` | `O(1)` block |
| Total | `O(B + G + t log G)` | `O(B + G)` |

With `G = 124,389`, the two tables occupy about `1.5 MB` and each query takes at most `17` comparisons.

A direct simulation builds `10^13` sequence terms in `O(n)` time and space, which exceeds both memory and time limits. Grouping by repeat count reduces the entire problem to `O(G + t log G)` time and under `2 MB` of table memory.
