# TAP2012E — Emma's Domino (SPOJ)

<https://www.spoj.com/problems/TAP2012E/>

## Problem

You receive a line of `N` standing domino pieces of height `H`, given by `N - 1` positive gaps `D_1, ..., D_{N-1}`. Keep both end pieces and the piece order fixed, moving the fewest interior pieces so every gap is at most `H`. Print the minimum number of moved pieces, or `-1` when impossible.

The input contains multiple test cases, each on two lines: `N` and `H`, followed by `D_1 ... D_{N-1}`. A final line `-1 -1` marks the end of input. Print one integer per test case on its own line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | Multiple cases until `-1 -1` |
| Piece count and height | `3 <= N <= 1000`, `1 <= H <= 50` |
| Consecutive gaps | `1 <= D_i <= 100` for `1 <= i <= N - 1` |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Each test case fits in fixed memory, while the stream of cases requires fast buffered input and output.

The sample input and output:

```
8 3
2 4 4 1 4 3 2
10 2
1 2 2 2 2 2 2 2 3
5 2
2 2 2 2
5 3
1 6 2 4
-1 -1
```

```
3
8
0
-1
```

## Idea

Imagine each domino carrying a slack budget that grows by `H` per step and shrinks by the real gap walked. Two unmoved pieces can bridge all pieces between them if and only if the later piece has at least as much slack. This reduces the task to the longest non-decreasing subsequence (each term at least the previous one) inside `[0, finalSlack]`.

We compute that length with patience sorting (a sorted array of smallest ending values updated by binary search). Each interior piece takes `O(log N)` time, using one flat array and no nested DP loop. A naive `O(N^2)` dynamic program checks every earlier piece for each index, doing up to half a million checks per case.

Keeping the most unmoved pieces directly minimizes the number of moved pieces.

## Why It Works

1. Set `P[0] = 0` and `P[i] = D_1 + ... + D_i`.
2. Unmoved pieces `i < j` bridge the gap when `P[j] - P[i] <= (j - i) * H`.
3. Every original gap obeys `D_k >= 1`, so `P[j] - P[i] >= j - i`. Any valid span splits into integer gaps in `[1, H]`.
4. Set `slackValues[i] = i * H - P[i]`. Then `P[j] - P[i] <= (j - i) * H` becomes `slackValues[i] <= slackValues[j]`.
5. Piece `0` has `slackValues[0] = 0`. If `finalSlack = slackValues[N - 1] < 0`, no chain reaches the end, so print `-1`.
6. Valid interior pieces satisfy `0 <= slackValues[i] <= finalSlack`. Any non-decreasing chain inside `[0, finalSlack]` links piece `0` to piece `N - 1`.
7. Searching for the first tail strictly greater than `curSlack` lets equal slack values extend the chain.

The key terms and formulas:

| Term | Meaning |
|---|---|
| `P[i]` | Original position of piece `i`, starting at `P[0] = 0` |
| `slackValues[i]` | `i * H - P[i]`, the spare distance budget at piece `i` |
| `finalSlack` | `slackValues[N - 1]`; negative means impossible |
| `tailValues[k]` | Smallest ending slack of a non-decreasing chain of length `k + 1` |
| `tailCount` | Maximum number of interior pieces that can stay unmoved |

The final answer for every feasible case is `(N - 2) - tailCount`.

Worked trace for the first sample case (`N = 8`, `H = 3`, gaps `2 4 4 1 4 3 2`):

```
positions: [0, 2, 6, 10, 11, 15, 18, 20]
slacks: [0, 1, 0, -1, 1, 0, 0, 1]
i=1 pos=2 slack=1 -> append tailValues[0]=1; tails=[1]
i=2 pos=6 slack=0 -> replace tailValues[0]=0; tails=[0]
i=3 pos=10 slack=-1 -> skip; tails=[0]
i=4 pos=11 slack=1 -> append tailValues[1]=1; tails=[0, 1]
i=5 pos=15 slack=0 -> replace tailValues[1]=0; tails=[0, 0]
i=6 pos=18 slack=0 -> append tailValues[2]=0; tails=[0, 0, 0]
moved = 6 - 3 = 3
```

Pieces `0`, `2`, `5`, `6`, and `7` stay in place, so `3` interior pieces move.

## Code

**Longest non-decreasing chain.** Filters interior pieces to `[0, finalSlack]` and updates `tailValues` with an upper-bound binary search.

```nim
proc minMovedPieces(
  pieceCount: int,
  slackValues: var array[maxPieceCount, int32],
  tailValues: var array[maxPieceCount, int32]
): int =
  let finalSlack = slackValues[pieceCount - 1]
  if finalSlack < 0:
    return -1
  var tailCount = 0
  let lastInterior = pieceCount - 2
  for pieceIdx in 1 .. lastInterior:
    let curSlack = slackValues[pieceIdx]
    if curSlack < 0 or curSlack > finalSlack:
      continue
    var lowIdx = 0
    var highIdx = tailCount
    while lowIdx < highIdx:
      let midIdx = (lowIdx + highIdx) shr 1
      if tailValues[midIdx] > curSlack:
        highIdx = midIdx
      else:
        lowIdx = midIdx + 1
    tailValues[lowIdx] = curSlack
    if lowIdx == tailCount:
      inc tailCount
  result = lastInterior - tailCount
```

The strict `>` check keeps equal slack values in the chain, avoiding a strict-increase bug. The range guard skips pieces that can never link to piece `0` or piece `N - 1`. Each case scans `pieceCount - 2` interior elements in `O(N log N)` time.

**Signed scanner.** Parses integers from the single bulk input buffer and accepts the minus sign for the `-1 -1` sentinel.

```nim
proc tryNextInt(inputData: string, scanPos: var int, outValue: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if (byteVal >= firstDigitValue and byteVal <= lastDigitValue) or byteVal == minusSignValue:
      break
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if int(inputData[scanPos]) == minusSignValue:
    isNegative = true
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + (byteVal - firstDigitValue)
    inc scanPos
  if isNegative:
    parsedValue = -parsedValue
  outValue = parsedValue
  result = true
```

Checking `minusSignValue` prevents the scanner from misreading `-1` as `1`. It skips spaces, tabs, blank lines, and line endings with zero token allocations. Each byte is visited once, so scanning costs `O(input bytes)`.

**Case loop and buffered output.** Computes `slackValues` on the fly, reuses fixed arrays across cases, and flushes output in `1 shl 18`-byte blocks.

```nim
proc solve() =
  let inputData = readStdinAll()
  var scanPos = 0
  var pieceCount = 0
  var pieceHeight = 0
  var slackValues: array[maxPieceCount, int32]
  var tailValues: array[maxPieceCount, int32]
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  slackValues[0] = 0
  while tryNextInt(inputData, scanPos, pieceCount) and tryNextInt(inputData, scanPos, pieceHeight):
    if pieceCount == -1 and pieceHeight == -1:
      break
    var prefixDist = 0
    var gapDist = 0
    for gapIdx in 1 ..< pieceCount:
      discard tryNextInt(inputData, scanPos, gapDist)
      prefixDist += gapDist
      slackValues[gapIdx] = int32(gapIdx * pieceHeight - prefixDist)
    let movedCount = minMovedPieces(pieceCount, slackValues, tailValues)
    if movedCount < 0:
      outputBuffer.add "-1\n"
    else:
      appendNonNegInt(outputBuffer, movedCount)
      outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)
```

Keeping `slackValues[0] = 0` outside the loop works because every case overwrites indices `1 ..< pieceCount`. Reusing `slackValues` and `tailValues` avoids per-case heap allocation, and `flushOutput` caps write calls.

## Complexity

The work separates into one bulk read, one `O(N log N)` pass per test case, and buffered output.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Slack build and patience sorting | `O(N log N)` per case | `O(N)` fixed (`maxPieceCount`) |
| Output write | `O(output bytes)` | `O(1)` (`1 shl 18` buffer) |

No dynamic allocation runs inside the test-case loop.

The total asymptotic bounds for `T` test cases of size up to `N`:

| Measure | Big O |
|---|---|
| Time | `O(sum(N log N) + input bytes)` |
| Space | `O(input bytes + N)` |

A naive `O(N^2)` DP performs up to fifty times more operations at `N = 1000`. Patience sorting needs roughly ten thousand comparisons per case.
