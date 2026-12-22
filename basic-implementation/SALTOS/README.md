# SALTOS — A los saltos (SPOJ)

Problem URL: https://www.spoj.com/problems/SALTOS/

## Problem

Given a sequence length `k`, count the permutations of `1..k` whose consecutive absolute differences take every value in `1..k-1`. Such a sequence is called a jolly jumper (also known as a graceful permutation).

Each input line contains one positive integer `k` (`k > 1`). The input ends with a line containing `0`, which produces no output. For each query before `0`, print the count on its own line.

The table below lists the input shape and judge limits.

| Field | Value |
| :--- | :--- |
| Input format | One integer `k` per line, terminated by `0` |
| Output format | One integer count per query line |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 bytes |

The statement leaves the maximum `k` unstated, so the program handles every known exact term up to `k = 73`.

Sample input:

```text
2
3
4
0
```

Sample output:

```text
2
4
4
```

## Idea

Looking up a precomputed count works like pulling an answer from an indexed reference shelf instead of rebuilding it on each visit. The program stores the exact OEIS A006967 counts for lengths `0` through `73` as strings and answers each query in constant time. Computing the count from scratch by backtracking grows exponentially and cannot finish large lengths inside one second.

Takeaway: a tiny constant table turns an exponential counting problem into one array lookup per query.

## Why It Works

Numbered facts connect the statement to the lookup table:

1. A sequence of length `k` has `k - 1` adjacent pairs, so using every difference `1..k-1` requires each difference to appear once.
2. Difference `k - 1` forces values `1` and `k` to sit next to each other.
3. The sample values (`2`, `4`, `4`) match graceful permutations of `1..k` (distinct values), not sequences with repeated entries.
4. Reversing a valid permutation or replacing each value `v` with `k + 1 - v` produces another valid permutation.
5. These counts match OEIS A006967, the number of graceful labelings of the path graph on `k` vertices.
6. The value for `k = 43` exceeds signed 64-bit integers, and `k = 73` has 40 digits, exceeding 128-bit integers.

The table below explains each role in the reduction.

| Term | Role |
| :--- | :--- |
| `k` | Length of the permutation and maximum allowed value |
| `1..k-1` | Required set of consecutive absolute differences |
| `gracefulCounts[k]` | Exact decimal string count for length `k` (OEIS A006967) |
| `0` | Sentinel value that stops input processing |

Storing decimal strings prevents both 64-bit and 128-bit integer overflow and removes number-to-string conversion cost.

For `k = 3` and `k = 4`, enumerating every permutation of `1..k` yields four valid sequences each:

```text
k=3 count=4
  (1, 3, 2) -> diffs [2, 1]
  (2, 1, 3) -> diffs [1, 2]
  (2, 3, 1) -> diffs [1, 2]
  (3, 1, 2) -> diffs [2, 1]
k=4 count=4
  (1, 4, 2, 3) -> diffs [3, 2, 1]
  (2, 3, 1, 4) -> diffs [1, 2, 3]
  (3, 2, 4, 1) -> diffs [1, 2, 3]
  (4, 1, 3, 2) -> diffs [3, 2, 1]
```

Each valid sequence has four symmetric images when distinct, explaining why counts for `k >= 3` are multiples of four.

The scanner skips non-digit bytes, stops at EOF or `0`, and clamps values above `73` during digit accumulation. Clamping prevents integer overflow on huge input tokens while keeping leading zeros at `0`.

## Code

Configuration and table start: sets compiler checks, buffer constants, and the first entries of `gracefulCounts` (which continues through index `73`).

```nim
{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readBlockBytes = 1 shl 16
const maxSupportedLength = 73

const gracefulCounts: array[maxSupportedLength + 1, string] = [
  "1",
  "1",
  "2",
  "4",
  "4",
  "8",
```

`flushBlockBytes` caps memory per output write at 256 KiB. `readBlockBytes` reads stdin in 64 KiB chunks. This block executes in O(1) time and holds 74 static strings.

Bulk input reader: fills one string `result` from stdin in 64 KiB blocks.

```nim
proc readAllInput(): string =
  var readChunk = newString(readBlockBytes)
  result = ""
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readBlockBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr readChunk[0], bytesRead)
```

The loop ends when `readBuffer` returns `0` or less. Using `copyMem` handles arbitrary line lengths, CRLF endings, and missing trailing newlines. Total cost is linear in the input byte count.

Hand digit scanner: reads the next non-negative integer starting at `scanPos`.

```nim
proc nextQuery(inputData: string, scanPos: var int, hasValue: var bool): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    hasValue = false
    return 0
  hasValue = true
  var parsedLength = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    if parsedLength <= maxSupportedLength:
      parsedLength = parsedLength * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return parsedLength
```

The first loop skips spaces, tabs, blank lines, and carriage returns. The `parsedLength <= maxSupportedLength` guard prevents overflow on oversized tokens while preserving leading zeros. `scanPos` advances once per byte across the entire input.

Query loop and buffered writer: looks up each query string and flushes output in 256 KiB blocks.

```nim
let inputData = readAllInput()
var scanPos = 0
var hasValue = false
var outputBuffer = ""

while true:
  let sequenceLength = nextQuery(inputData, scanPos, hasValue)
  if not hasValue or sequenceLength == 0:
    break
  if sequenceLength <= maxSupportedLength:
    outputBuffer.add gracefulCounts[sequenceLength]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

The loop terminates on EOF or the sentinel `0`. Checking `sequenceLength <= maxSupportedLength` avoids out-of-bounds reads when runtime checks are off. Output cost is linear in the emitted byte count.

## Complexity

Let `B` be the input size in bytes, `Q` be the number of queries before `0`, and `M` be the output size in bytes.

The table below gives time and space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read (`readAllInput`) | `O(B)` | `O(B)` |
| Token scanning (`nextQuery`) | `O(B)` | `O(1)` |
| Table lookup and buffering | `O(Q + M)` | `O(flushBlockBytes)` |
| Total | `O(B + Q + M)` | `O(B + flushBlockBytes)` |

The table occupies constant space because `maxSupportedLength` is fixed at `73`.

A naive backtracking search tests up to `k!` permutations per query, which grows super-exponentially and times out far below `k = 73`. Takeaway: reading once, scanning by index, and buffering output match the byte size of the input and output.
