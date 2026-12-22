# WPC5F — Parade (SPOJ)

https://www.spoj.com/problems/WPC5F/

## Problem

You are given `n` participants with distinct heights from `1` to `n` and a set `A` of `k` positions. Count the orderings where position `j` is shorter than position `j - 1` if and only if `j` belongs to `A`, modulo `1000000009`.

**Input:**

- Line 1 contains two space-separated integers, `n` and `k`.
- Line 2 contains `k` distinct integers, the positions in `A`.

**Output:**

- Print one integer: the number of valid orderings modulo `1000000009`.

This table lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Participants `n` | `1 <= n <= 700` |
| Descent count `k` | `0 <= k <= n - 1` |
| Each position `i` in `A` | `2 <= i <= n`, all unique |
| Modulus | `1000000009` |
| Time limit | `4 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample asks for `n = 3` and `A = {2}`, and `2 1 3` and `3 1 2` are the two valid orderings.

```text
Input:
3 1
2

Output:
2
```

## Idea

Imagine inserting cards into a sorted hand one at a time, tracking only the new card's rank (its position by height among the cards placed so far). This program runs dynamic programming over the prefix length and the last element's rank. Each prefix step computes all `length` rank counts with one prefix or suffix sum in `O(1)` time per rank. Trying every permutation would take `O(n!)` time, while this table finishes in `O(n^2)` time.

The rank of the last element alone determines which next moves preserve every earlier comparison.

## Why It Works

1. Only relative order matters inside a prefix of length `length`. Two prefixes with the same comparison pattern and the same final rank extend in identical ways.
2. Appending a new element of rank `r` (from `1` to `length`) shifts every earlier element of rank `>= r` up by one. Earlier elements of rank `< r` keep their old ranks.
3. The new element is shorter than the previous element (a descent at `length`) when `r <= prevRank`. Its count is the suffix sum of `prevWays[r .. length - 1]`.
4. The new element is taller than the previous element (an ascent at `length`) when `r > prevRank`. Its count is the prefix sum of `prevWays[1 .. r - 1]`.
5. Each transition adds two values below `1000000009`. One subtraction replaces integer division for the modulo step.
6. When `k = 0`, no positions are marked in `isDescent`, so only the strictly increasing ordering reaches `rank = n` with count `1`.

This table lists every term in the recurrence.

| Term | Meaning |
| :--- | :--- |
| `isDescent[length]` | `true` when position `length` belongs to `A` |
| `prevWays[rank]` | Valid prefixes of length `length - 1` ending at `rank` |
| `currWays[rank]` | Valid prefixes of length `length` ending at `rank` |
| `runningSum` | Rolling prefix or suffix sum modulo `1000000009` |
| `modValue` | `1000000009`, the output modulus |

Here is the script-generated trace for `n = 4` and `A = {2, 4}` (pattern: down, up, down).

| `length` | Step | `currWays[1 .. length]` | Row sum |
| :--- | :--- | :--- | :--- |
| `1` | start | `[1]` | `1` |
| `2` | down (`2` in `A`) | `[1, 0]` | `1` |
| `3` | up (`3` not in `A`) | `[0, 1, 1]` | `2` |
| `4` | down (`4` in `A`) | `[2, 2, 1, 0]` | `5` |

The final row sums to `5`, matching the five valid orderings: `(2, 1, 4, 3)`, `(3, 1, 4, 2)`, `(3, 2, 4, 1)`, `(4, 1, 3, 2)`, and `(4, 2, 3, 1)`.

## Code

Each block below is copied verbatim from `solution.nim`.

### Constants and Buffers

```nim
const
  maxParticipants = 700
  modValue = 1000000009
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  isDescent: array[maxParticipants + 1, bool]
  prevWays: array[maxParticipants + 1, int]
  currWays: array[maxParticipants + 1, int]
```

These declarations allocate fixed global buffers and DP arrays once at startup. The arrays hold indices `0 .. 700` to avoid per-case allocation or bounds surprises. Space is constant at `512 KiB` for I/O plus about `12 KiB` for DP state.

### Buffered Input Scanner

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

`readNextInt` reads stdin in `256 KiB` chunks and parses non-negative integers without allocating strings. Skipping every byte outside `'0' .. '9'` handles blank lines, tabs, `CRLF`, and missing trailing newlines. Total cost is `O(input bytes)`.

### Buffered Output Writer

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  if rem == 0:
    revDigits[0] = '0'
    digitCount = 1
  else:
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
  if outputPos + digitCount + 1 > outputBufSize:
    flushOutput()
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

`writeIntLine` formats one integer into a `256 KiB` output buffer and flushes when full. Using `rem - quot * 10` avoids modulo syntax differences while keeping division exact. Total cost is `O(digits)`.

### Rank Dynamic Programming

```nim
proc solve() =
  var participantCount = 0
  var descentCount = 0
  if not readNextInt(participantCount):
    return
  if not readNextInt(descentCount):
    return
  for idx in 0 .. participantCount:
    isDescent[idx] = false
  var descentIndex = 0
  for idx in 1 .. descentCount:
    if not readNextInt(descentIndex):
      break
    if descentIndex >= 2 and descentIndex <= participantCount:
      isDescent[descentIndex] = true
  prevWays[1] = 1
  for length in 2 .. participantCount:
    if isDescent[length]:
      var runningSum = 0
      currWays[length] = 0
      var rank = length - 1
      while rank >= 1:
        runningSum += prevWays[rank]
        if runningSum >= modValue:
          runningSum -= modValue
        currWays[rank] = runningSum
        dec rank
    else:
      var runningSum = 0
      currWays[1] = 0
      for rank in 2 .. length:
        runningSum += prevWays[rank - 1]
        if runningSum >= modValue:
          runningSum -= modValue
        currWays[rank] = runningSum
    for rank in 1 .. length:
      prevWays[rank] = currWays[rank]
  var totalWays = 0
  for rank in 1 .. participantCount:
    totalWays += prevWays[rank]
    if totalWays >= modValue:
      totalWays -= modValue
  writeIntLine(totalWays)
  flushOutput()

solve()
```

`solve` marks `isDescent` regardless of index order and fills `currWays` for each `length` from `2` to `participantCount`. The descent branch sets `currWays[length] = 0` and sweeps downward with a suffix sum. The ascent branch sets `currWays[1] = 0` and sweeps upward with a prefix sum. Total work is about `n * (n + 1) / 2` additions and conditional subtractions.

## Complexity

This table summarizes time and space cost for each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and mark `isDescent` | `O(n + k)` | `O(n)` |
| Rank DP transitions | `O(n^2)` | `O(n)` |
| Final sum and output | `O(n)` | `O(1)` |
| **Total** | **`O(n^2)`** | **`O(n)`** |

Total time is `O(n^2)` and total auxiliary space is `O(n)` (plus fixed I/O buffers). Checking every permutation directly would cost `O(n!)`, which is impossible at `n = 700`.

For `n = 700`, the DP performs roughly `245000` simple integer additions and finishes well inside the limit.
