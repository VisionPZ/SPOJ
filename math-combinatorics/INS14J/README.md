# INS14J — Checkers (SPOJ)

https://www.spoj.com/problems/INS14J/

## Problem

Two players take turns moving checkers on an infinite first-quadrant grid where every occupied diagonal `y = x + k` holds at most one checker. A move slides one checker south-west by `d >= 1` cells without crossing below zero, and shifts the checker on the next higher occupied diagonal north-east by `d` cells.

The first line holds `T`, the number of test cases. Each case starts with `N`, followed by `N` lines containing integer coordinates `x[i]` and `y[i]`.

Print `Yes` if the first player can force a win under normal play (last move wins), and `No` otherwise.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 20` |
| Checkers `N` | `1 <= N <= 10000` |
| Coordinates `x[i], y[i]` | `0 <= x[i], y[i] <= 10^9` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

No other checker moves when a player slides the checker on the highest occupied diagonal.

Sample input:

```text
1
5
1 0
1 2
2 5
4 2
4 4
```

Sample output:

```text
Yes
```

## Idea

Treat each checker's distance to the grid axes like stones sitting on a staircase step. Sliding a checker south-west moves stones one step higher toward the top diagonal, and sliding the top checker drops stones off the board.

Sort the checkers by diagonal index `k = y - x` and compute the bitwise XOR (exclusive OR) of `min(x, y)` on every odd-ranked checker counted from the highest diagonal down. Each test case runs in `O(N log N)` time with `O(N)` fixed memory, while exploring game states directly grows exponentially with `N` and coordinate size.

## Why It Works

1. Moving a checker by `(d, d)` preserves `k = y - x`, so the sorted order of occupied diagonals never changes.
2. Checker `i` can move south-west by at most `m_i = min(x_i, y_i)` steps before reaching `x = 0` or `y = 0`.
3. Shifting a checker south-west by `d` decreases its own `m` by `d` and increases the next higher checker's `m` by `d` (or removes `d` from the game at the top diagonal).
4. Label the checkers from highest diagonal to lowest as `s_1, s_2, ..., s_N`; this matches Staircase Nim (stones move from `s_r` to `s_{r-1}`, or off the board from `s_1`).
5. Every legal move changes exactly one odd-indexed value (`s_1, s_3, s_5, ...`) by `+d` or `-d` with `d > 0`.
6. When `nimSum = s_1 xor s_3 xor s_5 xor ...` equals `0`, every move changes one term and makes `nimSum` non-zero.
7. When `nimSum` is non-zero, let `b` be the highest set bit of `nimSum`; pick an odd-indexed `s_r` with bit `b` set and move `d = s_r - (s_r xor nimSum) > 0` steps down to restore `nimSum = 0`.
8. The potential `sum(r * s_r)` strictly drops by `d` on each turn and stays non-negative, so the game always ends in a losing `nimSum = 0` state.

This table defines the key values used to pack and score each checker.

| Term | Meaning |
| --- | --- |
| `diagonalKey` | Shifted diagonal `y - x + 10^9`, non-negative in `[0, 2 * 10^9]` |
| `moveLimit` | Maximum south-west distance `min(x, y)` in `[0, 10^9]` |
| `packedCheckers` | Flat array packing `(diagonalKey shl 30) or moveLimit` into one `int64` |
| `nimSum` | XOR of `moveLimit` on odd ranks counted from the highest diagonal down |

Packing both fields into a single non-negative `int64` lets the sort compare one integer word without extra structs.

This trace shows the sample board before and after the example move.

```text
Sample trace (sorted from highest diagonal down):
  rank 1 (odd ): (2, 5)  k= 3  m=2  nimSum -> 2
  rank 2 (even): (1, 2)  k= 1  m=1  (skipped)
  rank 3 (odd ): (4, 4)  k= 0  m=4  nimSum -> 6
  rank 4 (even): (1, 0)  k=-1  m=0  (skipped)
  rank 5 (odd ): (4, 2)  k=-2  m=2  nimSum -> 4
Final nimSum = 4 -> Yes

After moving (4, 2) SW by 1 and (1, 0) NE by 1:
  rank 1 (odd ): (2, 5)  k= 3  m=2  nimSum -> 2
  rank 2 (even): (1, 2)  k= 1  m=1  (skipped)
  rank 3 (odd ): (4, 4)  k= 0  m=4  nimSum -> 6
  rank 4 (even): (2, 1)  k=-1  m=1  (skipped)
  rank 5 (odd ): (3, 1)  k=-2  m=1  nimSum -> 7
Final nimSum = 7 -> Yes
```

Both states have non-zero `nimSum`, so the opening move hands a winning position to the second player.

## Code

Fixed-size buffers and packing constants eliminate heap allocation during parsing, sorting, and output.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxCheckers = 10005
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 8
  firstDigitCode = 48
  diagonalOffset = 1000000000'i64
  moveShiftBits = 30
  moveMask = (1'i64 shl moveShiftBits) - 1'i64

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  packedCheckers: array[maxCheckers, int64]
  scratchCheckers: array[maxCheckers, int64]
```

`diagonalOffset` keeps `diagonalKey` non-negative across `[-10^9, 10^9]`. `moveShiftBits = 30` reserves bits `0..29` for `moveLimit <= 10^9 < 2^30`, leaving the packed key below `2.2 * 10^18`.

Buffered byte reading and scanning parse non-negative integers in linear time without splitting tokens.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Checking `ch > ' '` skips spaces, tabs, blank lines, and carriage returns identically. The scanner handles missing trailing newlines because `nextByte` ends the digit loop cleanly at EOF.

Buffered output batches every `Yes` or `No` line in one 256 KiB array and flushes at exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeAnswer(firstWins: bool) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if firstWins:
    outputBuf[outputPos] = 'Y'
    outputBuf[outputPos + 1] = 'e'
    outputBuf[outputPos + 2] = 's'
    outputBuf[outputPos + 3] = '\n'
    outputPos += 4
  else:
    outputBuf[outputPos] = 'N'
    outputBuf[outputPos + 1] = 'o'
    outputBuf[outputPos + 2] = '\n'
    outputPos += 3
```

`flushMargin = 8` leaves room for the longest answer line before flushing. Each write costs `O(1)` time.

Iterative bottom-up merge sort orders the packed checkers by ascending diagonal in guaranteed `O(N log N)` time.

```nim
proc mergeSortCheckers(count: int) =
  var runWidth = 1
  while runWidth < count:
    var leftStart = 0
    while leftStart < count:
      let mid = leftStart + runWidth
      let rightEnd = if mid + runWidth < count: mid + runWidth else: count
      if mid < rightEnd:
        var leftIdx = leftStart
        var rightIdx = mid
        var destIdx = leftStart
        while leftIdx < mid and rightIdx < rightEnd:
          if packedCheckers[leftIdx] <= packedCheckers[rightIdx]:
            scratchCheckers[destIdx] = packedCheckers[leftIdx]
            inc leftIdx
          else:
            scratchCheckers[destIdx] = packedCheckers[rightIdx]
            inc rightIdx
          inc destIdx
        while leftIdx < mid:
          scratchCheckers[destIdx] = packedCheckers[leftIdx]
          inc leftIdx
          inc destIdx
        while rightIdx < rightEnd:
          scratchCheckers[destIdx] = packedCheckers[rightIdx]
          inc rightIdx
          inc destIdx
        for copyIdx in leftStart ..< rightEnd:
          packedCheckers[copyIdx] = scratchCheckers[copyIdx]
      leftStart = rightEnd
    runWidth = runWidth shl 1
```

Doubling `runWidth` avoids recursion stack risk and quicksort worst cases. Sorting touches only `packedCheckers[0 ..< count]` and `scratchCheckers[0 ..< count]`.

`solveCase` steps backward by two from the highest diagonal and XORs the masked move counts.

```nim
proc solveCase(checkerCount: int): bool =
  mergeSortCheckers(checkerCount)
  var nimSum = 0'i64
  var pos = checkerCount - 1
  while pos >= 0:
    nimSum = nimSum xor (packedCheckers[pos] and moveMask)
    pos -= 2
  result = nimSum != 0'i64
```

Starting at `checkerCount - 1` hits ranks `1, 3, 5, ...` from the top diagonal regardless of whether `checkerCount` is even or odd. `and moveMask` strips `diagonalKey` in one instruction.

`main` loops over all test cases, packs each coordinate pair, prints each verdict, and flushes output once at the end.

```nim
proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for caseIdx in 0 ..< caseCount:
    var checkerCountRaw = 0'i64
    if not readNextInt64(checkerCountRaw):
      break
    let checkerCount = int(checkerCountRaw)
    for itemIdx in 0 ..< checkerCount:
      var coordX = 0'i64
      var coordY = 0'i64
      discard readNextInt64(coordX)
      discard readNextInt64(coordY)
      let diagonalKey = coordY - coordX + diagonalOffset
      let moveLimit = if coordX < coordY: coordX else: coordY
      packedCheckers[itemIdx] = (diagonalKey shl moveShiftBits) or moveLimit
    writeAnswer(solveCase(checkerCount))
  flushOutput()

main()
```

Computing `coordY - coordX + diagonalOffset` in `int64` prevents overflow across the full `2 * 10^9` diagonal span. `flushOutput()` ensures short inputs never lose buffered output lines.

## Complexity

This table gives the time and space cost for each phase and for the whole program.

| Phase | Time | Space |
| --- | --- | --- |
| Read and pack input | `O(sum(N))` | `O(max(N) + B)` |
| Merge sort per case | `O(N log N)` | `O(max(N))` |
| XOR parity scan | `O(N)` | `O(1)` |
| Buffered output | `O(T)` | `O(B)` |
| Total | `O(sum(N log N))` | `O(max(N) + B)` |

Here `B = 2^18` bytes is the fixed size of each I/O buffer. For the worst legal input (`T = 20`, `N = 10000`), total sorting work is roughly `2.6 * 10^6` comparisons, while direct game-tree search grows exponentially with both `N` and coordinate values.
