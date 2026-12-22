# ORGNZ — Organizator (SPOJ)

https://www.spoj.com/problems/ORGNZ/

## Problem

There are `N` clubs, each with a positive member count. Choose a positive team size `k` dividing at least two clubs, and maximize `k` times that club count.

The first line holds one integer `N`, the number of clubs. The second line holds `N` space-separated integers, the member count of each club.

Print one integer, the maximum possible number of finalists across all valid team sizes.

This table lists the constraints and judge limits from the statement.

| Parameter | Limit |
| :--- | :--- |
| Clubs (`N`) | `2 <= N <= 200,000` |
| Club size (`s`) | `1 <= s <= 2,000,000` |
| Time limit | `1 s` |
| Memory limit | `1,536 MB` |
| Source limit | `50,000 B` |

The largest valid answer is `200,000 * 2,000,000 = 400,000,000,000`, which requires a 64-bit integer.

The sample inputs and outputs follow verbatim.

```text
3
1 2 4
```

```text
4
```

```text
2
1 5
```

```text
2
```

## Idea

Think of sorting every club into numbered bins by size, then walking a ruler of step `k` across the bins to count every hit. This method is a harmonic multiple sweep (an array count summed across multiples `k, 2k, 3k, ...`). It touches `O(M log M)` slots total, where `M` is the largest club size.

A naive scan checks every club against every candidate team size and costs `O(N * M)` steps, which times out at `4 * 10^11`. Grouping identical club sizes in a frequency array turns division checks into simple additions across multiples.

A single sweep over multiples finds the exact maximum without factoring any number.

## Why It Works

1. Team size `k = 1` divides every club size, and `N >= 2`, so `bestFinalists` always starts at least at `N`.
2. A club participates if and only if its size is a multiple of `k`.
3. Summing `clubCountBySize[multiple]` for `multiple = k, 2k, ... <= maxSize` counts all clubs divisible by `k`.
4. Any `k` larger than `maxSize / 2` has no larger multiple up to `maxSize`, so its only participating clubs share the exact size `k`.
5. Checking repeated exact sizes while reading input covers every `k > maxSize / 2` in constant time per club.
6. The sweep then checks only `2 <= k <= maxSize / 2` and skips any `k` with fewer than two matching clubs.

This table defines each variable and expression in the solver.

| Expression | Meaning |
| :--- | :--- |
| `clubCountBySize[s]` | Number of clubs with exact size `s` |
| `maxSize` | Largest club size read from input |
| `halfLimit = maxSize shr 1` | Largest `teamSize` that can have two distinct multiples |
| `sameSizeCount` | Count of clubs matching the current `clubSize` |
| `matchingClubs` | Total clubs divisible by the current `teamSize` |
| `candidateFinalists` | Product `teamSize * matchingClubs` in 64-bit math |
| `bestFinalists` | Highest valid finalist total seen so far |

Together, the input pass and harmonic sweep evaluate every valid team size `k >= 1` exactly once.

For the clubs `[6, 6, 12, 18]`, `maxSize = 18` and `bestFinalists` starts at `4`. The input pass also sees `sameSizeCount = 2` for `6`, updating `bestFinalists` to `12`.

This table traces every `teamSize` in `2 .. 9` that hits at least one club in `[6, 6, 12, 18]`.

| `teamSize` | Hit sizes | `matchingClubs` | Valid (`>= 2`) | Finalists | `bestFinalists` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `2` | `6, 12, 18` | `4` | yes | `8` | `12` |
| `3` | `6, 12, 18` | `4` | yes | `12` | `12` |
| `4` | `12` | `1` | no | `-` | `12` |
| `6` | `6, 12, 18` | `4` | yes | `24` | `24` |
| `9` | `18` | `1` | no | `-` | `24` |

Size `6` wins because all four clubs divide evenly by `6`, producing `24` finalists.

## Code

Bulk input reads standard input once in `64 KiB` chunks into a single string buffer.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This avoids per-line read overhead and handles arbitrary blank lines or missing trailing newlines. Cost is `O(input bytes)`.

The scanner walks `inputData` by index and parses non-negative integers without allocating token strings.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

It skips spaces, tabs, blank lines, and carriage returns safely because all input numbers are positive. Leading zeros accumulate naturally as zero.

Output appends into one pre-sized buffer and writes in `256 KiB` blocks, followed by a final flush.

```nim
proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendOutputLine(outputBuffer: var string, value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` avoids repeated allocations and caps buffer memory at `flushBlockBytes`.

The counting pass fills `clubCountBySize`, tracks `maxSize`, and scores every repeated exact club size immediately.

```nim
  var clubCountBySize = newSeq[int32](maxClubSize + 1)
  var maxSize = 0
  var bestFinalists: int64 = int64(clubCount)
  for _ in 0 ..< clubCount:
    var clubSize = 0
    if not readNextInt(inputData, scanPos, clubSize):
      break
    inc clubCountBySize[clubSize]
    let sameSizeCount = int64(clubCountBySize[clubSize])
    if sameSizeCount >= 2:
      let candidateFinalists = int64(clubSize) * sameSizeCount
      if candidateFinalists > bestFinalists:
        bestFinalists = candidateFinalists
    if clubSize > maxSize:
      maxSize = clubSize
```

The `int32` count holds up to `200,000` without overflowing, and `int64` prevents overflow in the product `clubSize * sameSizeCount`. This handles every candidate team size above `maxSize / 2` in `O(N)` time.

The sweep loop walks each `teamSize` from `2` through `maxSize shr 1` and sums counts at all multiples up to `maxSize`.

```nim
  let halfLimit = maxSize shr 1
  for teamSize in 2 .. halfLimit:
    var matchingClubs: int64 = 0
    var multiple = teamSize
    while multiple <= maxSize:
      matchingClubs += int64(clubCountBySize[multiple])
      multiple += teamSize
    if matchingClubs >= 2:
      let candidateFinalists = int64(teamSize) * matchingClubs
      if candidateFinalists > bestFinalists:
        bestFinalists = candidateFinalists
```

The guard `matchingClubs >= 2` rejects lone clubs before updating `bestFinalists`. Multiplication in `int64` keeps totals up to `4 * 10^11` exact on both 32-bit and 64-bit systems.

## Complexity

Let `N` be the number of clubs and `M` be `maxSize` (at most `2,000,000`).

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(N)` | `O(N)` bytes |
| Frequency count and exact-size check | `O(N)` | `O(M)` (`int32` array, about `8 MB`) |
| Multiple sweep (`2 .. M / 2`) | `O(M log M)` | `O(1)` |
| Output buffer and flush | `O(1)` | `O(1)` (`256 KiB` cap) |
| Total | `O(N + M log M)` | `O(N + M)` |

A naive loop tests every team size against every club in `O(N * M)` time.

The harmonic sweep finishes in `O(N + M log M)` time and `O(N + M)` space.
