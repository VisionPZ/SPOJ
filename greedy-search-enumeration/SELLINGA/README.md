# SELLINGA — Selling Art (SPOJ)

Problem URL: <https://www.spoj.com/problems/SELLINGA/>

## Problem

You are given `N` closed integer time intervals `[s_i, f_i]` inside a day from second `0` to second `399,999`. Pick the smallest set of integer timestamps so every interval contains at least one chosen timestamp. If multiple minimum-size sets exist, output the one with the earliest break times in order.

The first input line holds `N`. Each of the next `N` lines holds two space-separated integers `s_i` and `f_i`, the enter and leave seconds for collector `i`.

Print the minimum break count `k` on the first line. Then print the `k` chosen timestamps in ascending order, one per line.

This table lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| Collectors `N` | `1 <= N <= 200,000` |
| Interval bounds | `0 <= s_i < f_i <= 399,999` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

All constraints leave the entire day inside a fixed array of `400,000` integer slots.

Sample 1:

```text
3
0 5
1 4
2 6
```

Output 1:

```text
1
2
```

Sample 2:

```text
3
0 1
2 3
4 5
```

Output 2:

```text
3
0
2
4
```

## Idea

Walk backward across the day and pin each uncovered interval at its left edge. Think of placing pins at the start of uncovered banners on a wall.

Each start second `startSec` only needs the smallest end second `minEnd[startSec]` among intervals starting there. A backward sweep from `maxStart` down to `minStart` picks `startSec` whenever `minEnd[startSec] < lastBreak`, then records `lastBreak = startSec`.

This backward greedy (always picking the rightmost uncovered interval's start) takes linear time `O(N + M)` for `M = 400,000` time slots without sorting. A naive forward sweep that pins breaks at right endpoints minimizes `k` but leaves break times too late.

The backward sweep finds both the smallest possible count `k` and the earliest possible time for every break at once.

## Why It Works

1. **Duplicate starts collapse to `minEnd[startSec]`.** A point inside `[startSec, minEnd[startSec]]` covers every longer interval starting at `startSec`.
2. **Chosen witness intervals are pairwise disjoint.** Each selected interval `[startSec, minEnd[startSec]]` ends strictly before `lastBreak`. Therefore the `k` witness intervals `[s_1, f_1], ..., [s_k, f_k]` satisfy `s_1 <= f_1 < s_2 <= f_2 < ... < s_k <= f_k`.
3. **Count `k` is optimal.** No single timestamp can lie inside two disjoint witness intervals, so every valid solution uses at least `k` timestamps.
4. **Every break time is pointwise minimum.** Any valid solution with `k` timestamps `(p_1 < p_2 < ... < p_k)` must place one timestamp `p_j` inside witness `[s_j, f_j]`. Thus `p_j >= s_j` holds simultaneously for every index `j`, making the backward sweep output lexicographically earliest.
5. **Reversing yields ascending order.** The sweep visits `startSec` from `maxStart` down to `minStart`. Printing `breaksReversed` from `breakCount - 1` down to `0` emits strictly increasing times.

This table names each term in the proof.

| Term | Meaning |
|---|---|
| `M` | Number of integer seconds in a day (`400,000`) |
| `minEnd[startSec]` | Smallest end second among intervals starting at `startSec`, or `noEndSentinel` |
| `lastBreak` | Earliest break time chosen so far during the backward sweep |
| `breaksReversed` | Selected break times stored in descending order |
| `breakCount` | Total number of breaks chosen |

Every interval starting at `startSec` stays covered when `minEnd[startSec] >= lastBreak`, since the scan ensures `startSec <= lastBreak`.

Worked example on `4` intervals: `[0, 3]`, `[2, 5]`, `[4, 7]`, and `[0, 6]`.

This table traces the backward scan after filling `minEnd`.

| `startSec` | `minEnd[startSec]` | `lastBreak` before | Condition `< lastBreak` | Action |
|---|---|---|---|---|
| `4` | `7` | `400000` | yes | pick `4`, set `lastBreak = 4` |
| `3` | `400000` | `4` | no | skip |
| `2` | `5` | `4` | no | skip |
| `1` | `400000` | `4` | no | skip |
| `0` | `3` | `4` | yes | pick `0`, set `lastBreak = 0` |

Reversing `breaksReversed = [4, 0]` outputs `k = 2` followed by `0` and `4`.

## Code

Fixed-size buffers and state arrays live in static memory.

```nim
const
  maxTime = 399_999
  timeSlots = maxTime + 1
  noEndSentinel = timeSlots
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48

var
  inputBuffer: array[inputBufferSize, char]
  inputPos: int
  inputLen: int
  outputBuffer: array[outputBufferSize, char]
  outputPos: int
  minEnd: array[timeSlots, int32]
  breaksReversed: array[timeSlots, int32]
```

Both `minEnd` and `breaksReversed` use `int32`, keeping total static memory around `3.7 MB`. Using `noEndSentinel = 400_000` marks empty seconds safely because every real `endSec` is at most `399_999`.

Bulk input reading refills a `256 KiB` byte buffer and scans non-negative integers without allocations.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuffer[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Skipping all bytes `<= ' '` handles blank lines, tabs, leading spaces, and `CRLF` endings cleanly. Parsing digits in place skips string splitting and handles arbitrary leading zeros with zero overflow.

Block output appends decimal digits into a `256 KiB` buffer and flushes before overflow or at program exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufferSize:
    flushOutput()
  if value == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[12, char]
    var digitCount = 0
    var rem = value
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos
```

The `flushMargin` guard leaves plenty of room for the largest timestamp (`6` digits plus newline). Writing whole `256 KiB` chunks avoids per-line stream calls on `200,000` output lines.

The main routine records `minEnd[startSec]`, sweeps from `maxStart` down to `minStart`, and prints breaks in ascending order.

```nim
proc main() =
  var intervalCount = 0
  if not readNextInt(intervalCount) or intervalCount <= 0:
    writeIntLine(0)
    flushOutput()
    return

  for slotIdx in 0 ..< timeSlots:
    minEnd[slotIdx] = int32(noEndSentinel)

  var minStart = timeSlots
  var maxStart = -1
  for _ in 0 ..< intervalCount:
    var startSec = 0
    var endSec = 0
    if not readNextInt(startSec):
      break
    if not readNextInt(endSec):
      break
    if endSec < int(minEnd[startSec]):
      minEnd[startSec] = int32(endSec)
    if startSec < minStart:
      minStart = startSec
    if startSec > maxStart:
      maxStart = startSec

  var lastBreak = noEndSentinel
  var breakCount = 0
  for startSec in countdown(maxStart, minStart):
    if int(minEnd[startSec]) < lastBreak:
      lastBreak = startSec
      breaksReversed[breakCount] = int32(startSec)
      inc breakCount

  writeIntLine(breakCount)
  for idx in countdown(breakCount - 1, 0):
    writeIntLine(int(breaksReversed[idx]))
  flushOutput()

main()
```

Tracking `minStart` and `maxStart` shrinks the sweep span when input intervals cluster inside a narrow window. Calling `flushOutput()` at the end writes any remaining tail bytes in `outputBuffer`.

## Complexity

Total runtime is `O(N + M)` with `O(M)` space, where `M = 400,000` is the number of seconds in a day.

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
|---|---|---|
| Initialize `minEnd` | `O(M)` | `O(M)` |
| Read intervals and update `minEnd` | `O(N)` | `O(1)` extra |
| Backward greedy sweep | `O(M)` | `O(M)` for `breaksReversed` |
| Buffered output write | `O(k)` (`k <= N`) | `O(1)` extra |
| Total | `O(N + M)` | `O(M)` |

Sorting intervals takes `O(N log N)` time, while direct indexing by timestamp keeps the work linear.
