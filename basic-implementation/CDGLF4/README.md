# CDGLF4 — Majority Party (SPOJ)

Problem URL: https://www.spoj.com/problems/CDGLF4/

## Problem

You get a line of houses where each house votes for one numbered party. For each range `[l, r]`, decide whether one contiguous block of identical votes covers more than half of the range.

Input gives `n` houses, their `n` party numbers, `M` queries, and `M` pairs `l r` (1-indexed). Output prints `yes` or `no` on its own line for each query.

The table lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Houses `n` | `n <= 10^5` |
| Party number `a[i]` | `a[i] <= 10^8` |
| Queries `M` | `M <= 10^5` |
| Query range | `1 <= l <= r <= n` |
| Time limit | 0.5 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every integer bound fits inside standard 32-bit and 64-bit types.

Sample input:

```text
5
2 2 2 3 3
2
2 5
2 4
```

Sample output:

```text
no
yes
```

## Idea

Think of a solid wooden plank that spans more than half of a shelf: it must cover the shelf's center mark. The program uses **maximal-run precomputation with a midpoint check** (storing each position's full block of matching neighbors). It costs `O(n)` preprocessing time and `O(1)` time per query.

A naive loop scans every house inside `[l, r]` for each query, which degrades to `O(n * M)` time. Checking only the center house turns every query into two array lookups and two clamps.

## Why It Works

1. Any query range `[l, r]` has length `L = r - l + 1`.
2. A winning block needs length strictly greater than `floor(L / 2)`.
3. Pick `middleIndex = floor((l + r) / 2)`.
4. At most `floor(L / 2)` houses sit strictly left of `middleIndex` inside `[l, r]`.
5. At most `floor(L / 2)` houses sit strictly right of `middleIndex` inside `[l, r]`.
6. No block can reach length `floor(L / 2) + 1` without touching `middleIndex`.
7. Therefore, the longest qualifying block inside `[l, r]` equals the maximal equal run of `middleIndex`, clamped to `[l, r]`.

The table defines every term in the query formula.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `middleIndex` | `(leftIndex + rightIndex) shr 1` | Floor midpoint of the query range |
| `startInRange` | `max(leftIndex, runStart[middleIndex])` | Clamped left end of the midpoint's run |
| `endInRange` | `min(rightIndex, runEnd[middleIndex])` | Clamped right end of the midpoint's run |
| `runLength` | `endInRange - startInRange + 1` | Length of that run inside the range |
| `halfLength` | `(rightIndex - leftIndex + 1) shr 1` | Floor of half the range size |

A query prints `yes` if and only if `runLength > halfLength`.

Consider the array `[2, 2, 2, 3, 3, 4]` (1-indexed). The table shows the precomputed run bounds for every house.

| Index | Vote | `runStart` | `runEnd` |
| :--- | :--- | :--- | :--- |
| 1 | 2 | 1 | 3 |
| 2 | 2 | 1 | 3 |
| 3 | 2 | 1 | 3 |
| 4 | 3 | 4 | 5 |
| 5 | 3 | 4 | 5 |
| 6 | 4 | 6 | 6 |

Every house inside a matching block shares the same start and end indices.

The table traces five queries on that array.

| Query `[l, r]` | Size `L` | `halfLength` | `middleIndex` | Clamped Run | `runLength` | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `[2, 5]` | 4 | 2 | 3 | `[2, 3]` | 2 | `no` |
| `[2, 4]` | 3 | 1 | 3 | `[2, 3]` | 2 | `yes` |
| `[1, 6]` | 6 | 3 | 3 | `[1, 3]` | 3 | `no` |
| `[4, 5]` | 2 | 1 | 4 | `[4, 5]` | 2 | `yes` |
| `[1, 3]` | 3 | 1 | 2 | `[1, 3]` | 3 | `yes` |

Clamping keeps `[2, 5]` from borrowing house `1` outside the query window.

Notes on guards:

- Storing `hasPrevious` instead of a magic sentinel handles `0` and negative party numbers safely.
- Using `int64` for parsed votes prevents 32-bit overflow if a party value exceeds `10^8`.
- Using `shr 1` computes exact integer floor division for positive lengths.

## Code

Each block below is copied verbatim from `solution.nim`.

Role: buffered I/O constants and byte-level integer scanner.

```nim
const
  flushBlockBytes = 1 shl 18
  initialInputCap = 1 shl 20
  firstDigitValue = 48
  lastDigitValue = 57
  minusChar = '-'

proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if (charCode >= firstDigitValue and charCode <= lastDigitValue) or
        inputData[scanPos] == minusChar:
      break
    inc scanPos
  if scanPos >= dataLength:
    return 0
  var isNegative = false
  if inputData[scanPos] == minusChar:
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  if isNegative:
    return -value
  return value
```

The scanner skips blank lines, spaces, and tabs without allocating token strings. Checking `scanPos >= dataLength` avoids reading past EOF on missing trailing newlines. Total cost across the whole input is `O(bytes)`.

Role: bulk input load and one-pass run-bound construction.

```nim
  var inputData = newStringOfCap(initialInputCap)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'

  var scanPos = 0
  let houseCount = int(nextInt(inputData, scanPos))
  if houseCount <= 0:
    return

  var runStart = newSeq[int32](houseCount + 1)
  var runEnd = newSeq[int32](houseCount + 1)
  var previousVote: int64 = 0
  var hasPrevious = false
  var currentStart: int32 = 1

  for houseIndex in 1 .. houseCount:
    let vote = nextInt(inputData, scanPos)
    if (not hasPrevious) or vote != previousVote:
      if hasPrevious:
        let previousEnd = int32(houseIndex - 1)
        var fillIndex = int(currentStart)
        while fillIndex < houseIndex:
          runEnd[fillIndex] = previousEnd
          inc fillIndex
      currentStart = int32(houseIndex)
      previousVote = vote
      hasPrevious = true
    runStart[houseIndex] = currentStart

  let finalEnd = int32(houseCount)
  var fillIndex = int(currentStart)
  while fillIndex <= houseCount:
    runEnd[fillIndex] = finalEnd
    inc fillIndex
```

Each index in `runEnd` is assigned once across the entire run, so the nested `while` loop stays linear. Using `hasPrevious` avoids failing on a party number equal to a sentinel. Total preprocessing cost is `O(n)`.

Role: midpoint query evaluation and block-buffered output.

```nim
  let queryCount = int(nextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)

  for queryIndex in 1 .. queryCount:
    let leftIndex = int(nextInt(inputData, scanPos))
    let rightIndex = int(nextInt(inputData, scanPos))
    let middleIndex = (leftIndex + rightIndex) shr 1
    var startInRange = int(runStart[middleIndex])
    if startInRange < leftIndex:
      startInRange = leftIndex
    var endInRange = int(runEnd[middleIndex])
    if endInRange > rightIndex:
      endInRange = rightIndex
    let runLength = endInRange - startInRange + 1
    let halfLength = (rightIndex - leftIndex + 1) shr 1
    if runLength > halfLength:
      outputBuffer.add "yes\n"
    else:
      outputBuffer.add "no\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Clamping both ends enforces the `[leftIndex, rightIndex]` boundary on runs that cross out of the range. Flushing every `262144` bytes caps buffer memory while keeping writes batched. Total query cost is `O(M)`.

## Complexity

The table summarizes time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Run-bound table build | `O(n)` | `O(n)` |
| Query answers | `O(M)` | `O(1)` extra |
| Output buffer | `O(M)` | `O(flushBlockBytes)` |
| Total | `O(n + M)` | `O(n)` |

The algorithm spends linear work once per house and constant work once per query.

By contrast, scanning each query range directly costs `O(n * M)` time. That quadratic approach fails the time limit when `n` and `M` both reach `10^5`.
