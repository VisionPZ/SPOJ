# DETECT — Detection of Extraterrestrial (SPOJ)

https://www.spoj.com/problems/DETECT/

## Problem

Each test case gives one lowercase string of length `N`. For every repeat count `X` from `1` to `N`, report the longest contiguous substring formed by concatenating `X` identical strings.

The first line holds `T`, the test count. Each of the next `T` lines holds one string of letters `'a'` to `'z'`.

For case `k`, print `Case #k:` followed by `N` space-separated integers. Output `0` when no substring repeats `X` times.

The table below lists the input bounds and judge limits.

| Field | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 200` |
| String length `N` | `N < 1000` |
| Characters | Lowercase `'a'` to `'z'` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Most test cases are short, and the worst case reaches `200` strings of length `999`.

```text
Input:
2
arisetocrat
noonnoonnoon

Output:
Case #1: 11 0 0 0 0 0 0 0 0 0 0
Case #2: 12 8 12 0 0 0 0 0 0 0 0 0
```

## Idea

Slide a copy of the string over itself by one shift distance, like holding two identical strips of tape side by side. A streak of matching letters marks a substring that repeats itself at that shift distance (period).

The algorithm scans every period `period` from `floor(N / 2)` down to `1`. Each position check costs `O(1)` time with zero branches on the letter match.

Checking every `(start, blockLength)` pair directly takes `O(N^3)` time per string. Counting matching streaks per period lowers the work to `O(N^2)` and writes each answer once.

## Why It Works

1. A substring of length `X * period` holds `X` copies of one block when every pair at distance `period` matches. That covers `(X - 1) * period` pairs.
2. Let `maxRun` be the longest consecutive run of indices `idx` where `S[idx] == S[idx + period]`. The largest repeat count with period `period` equals `1 + floor(maxRun / period)`.
3. Any `X` up to `maxRepeat` needs `(X - 1) * period` matching pairs. The run prefix builds a valid substring of length `X * period`.
4. Scanning `period` from `floor(N / 2)` down to `1` visits larger block lengths first. The first time an index `repeatCount` receives a value, that value is guaranteed maximal.
5. Period `period` cannot beat `highestRepeat` when `signalLen - period < highestRepeat * period`, because the scan lacks enough positions.

The table below defines each term used in the scan.

| Term | Meaning |
| --- | --- |
| `signalLen` | Length `N` of the current string |
| `period` | Shift distance and candidate block length |
| `limit` | Number of valid comparisons, equal to `signalLen - period` |
| `neededRun` | Minimum streak length `highestRepeat * period` to beat the current best count |
| `currentRun` | Active consecutive match count ending at `idx` |
| `maxRun` | Longest match streak seen for the current `period` |
| `maxRepeat` | Largest repeat count `1 + floor(maxRun / period)` for this `period` |
| `highestRepeat` | Largest `X` already filled by a larger period |

Every update assigns `bestLength[repeatCount] = repeatCount * period` once for `repeatCount` in `(highestRepeat + 1)..maxRepeat`.

The table below traces the second sample `noonnoonnoon` (`N = 12`).

| `period` | `limit` | Match bits (`S[idx] == S[idx + period]`) | `maxRun` | `maxRepeat` | Update |
| --- | --- | --- | --- | --- | --- |
| `6` | `6` | `000000` | `0` | `1` | none |
| `5` | `7` | `0101010` | `1` | `1` | none |
| `4` | `8` | `11111111` | `8` | `3` | `X = 2 -> 8`, `X = 3 -> 12` |
| `3` | `9` | `101010101` | `1` | `1` | none |
| `2` | `10` | `0000000000` | `0` | `1` | none |
| `1` | `11` | `01010101010` | `1` | `2` | none (`2 <= highestRepeat`) |

The run of `8` matches at `period = 4` fills both `X = 2` (`8`) and `X = 3` (`12`). Starting with `bestLength[1] = 12` gives `Case #2: 12 8 12 0 0 0 0 0 0 0 0 0`.

## Code

Input helper: reads all input lines into one buffer and exposes index-based scanners.

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readAllInput(): string =
  result = ""
  var lineText = ""
  while readLine(stdin, lineText):
    result.add(lineText)
    result.add('\n')

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    result = result * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos

proc nextTokenBounds(inputData: string, scanPos: var int, startPos: var int, tokenLen: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  startPos = scanPos
  while scanPos < totalLen and inputData[scanPos] > ' ':
    inc scanPos
  tokenLen = scanPos - startPos
```

`nextTokenBounds` skips spaces, tabs, and line breaks so each string stays in `inputData` without copying. Cost is `O(inputBytes)` total across the entire file.

Period scan: computes the longest match streak for each descending period and fills newly reached repeat counts.

```nim
proc computeMaxRepeats(inputData: string, startPos: int, signalLen: int, bestLength: var seq[int]) =
  if bestLength.len <= signalLen:
    bestLength.setLen(signalLen + 1)
  for repeatCount in 1..signalLen:
    bestLength[repeatCount] = 0
  if signalLen == 0:
    return
  bestLength[1] = signalLen
  var highestRepeat = 1
  let maxPeriod = signalLen shr 1
  for period in countdown(maxPeriod, 1):
    let limit = signalLen - period
    let neededRun = highestRepeat * period
    if limit < neededRun:
      continue
    var currentRun = 0
    var maxRun = 0
    let shiftPos = startPos + period
    for idx in 0..<limit:
      let matched = int(inputData[startPos + idx] == inputData[shiftPos + idx])
      currentRun = (currentRun + 1) * matched
      if currentRun > maxRun:
        maxRun = currentRun
    if maxRun >= neededRun:
      let maxRepeat = 1 + (maxRun div period)
      for repeatCount in (highestRepeat + 1)..maxRepeat:
        bestLength[repeatCount] = repeatCount * period
      highestRepeat = maxRepeat
```

Multiplying by `matched` resets `currentRun` to `0` on mismatch without a branch on the letter test. Checking `limit < neededRun` skips periods that cannot exceed `highestRepeat`, and `bestLength` is reused across cases.

Driver: processes every case and writes answers in 256 KiB blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var bestLength = newSeq[int](1024)
  for caseNumber in 1..testCount:
    var startPos = 0
    var signalLen = 0
    nextTokenBounds(inputData, scanPos, startPos, signalLen)
    computeMaxRepeats(inputData, startPos, signalLen, bestLength)
    outputBuffer.add("Case #")
    outputBuffer.add($caseNumber)
    outputBuffer.add(':')
    for repeatCount in 1..signalLen:
      outputBuffer.add(' ')
      outputBuffer.add($bestLength[repeatCount])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

`outputBuffer` flushes every `flushBlockBytes` bytes and once more after the loop. Total output work is linear in the printed byte count.

## Complexity

Total work is `O(T * N^2)` time and `O(inputBytes + N)` space.

The table below breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(inputBytes)` | `O(inputBytes)` |
| Reset `bestLength` | `O(N)` per case | `O(N)` reused |
| Descending period scan | `O(N^2)` per case | `O(1)` extra |
| Fill `bestLength` updates | `O(N)` per case total | `O(1)` extra |
| Buffered output | `O(outputBytes)` | `O(flushBlockBytes)` |
| Total | `O(T * N^2)` | `O(inputBytes + N)` |

A brute-force check over all `(start, period)` pairs takes `O(T * N^3)` time. Descending period scans keep every case under `374250` byte comparisons with `O(1)` working memory.
