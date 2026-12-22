# BISHOP2 — Chessboard Billiard (SPOJ)

Problem URL: https://www.spoj.com/problems/BISHOP2/

## Problem

An $n \times m$ chessboard holds billiard balls that move along diagonals and bounce off the four edges.
Find the maximum number of balls placed on the board so that no ball can reach another in one shot.

Each input line contains two integers $n$ and $m$ separated by whitespace.
Print one line per input pair containing the maximum count of non-attacking billiard balls.

The table lists the statement bounds and judge limits.

| Parameter | Value |
| :--- | :--- |
| Board rows ($n$) | $2 \le n \le 10^6$ |
| Board columns ($m$) | $2 \le m \le 10^6$ |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source cap | 50000 bytes |

Multiple input pairs appear until end of file, and each line produces one answer.

Sample input:

```text
3 4
2 2
5 5
```

Sample output:

```text
2
2
5
```

## Idea

The answer equals $\gcd(n - 1, m - 1) + 1$, where $\gcd$ is the greatest common divisor.
Think of unfolding the board like a mirror hallway: every bouncing diagonal becomes a straight line wrapping around a loop.

The algorithm runs Euclid's remainder loop on $n - 1$ and $m - 1$ in $O(\log \min(n, m))$ time per pair.
Simulating trajectories across all $n \cdot m$ squares would require up to $10^{12}$ steps and fail the time limit.

Two integers determine the entire answer without building the board.

## Why It Works

1. Index squares by $(r,c)$ with $0\le r\le A$ and $0\le c\le B$, where $A=n-1$ and $B=m-1$.
2. Reflecting across a board edge mirrors the board into a torus (wrap-around grid) of size $2A\times 2B$.
3. Diagonal shots unfold to slope $+1$ lines keeping $d=(x-y)\bmod 2g$ constant, where $g=\gcd(A,B)$.
4. By Bézout's identity, one line visits every torus cell with that $d$, and reversing direction merges $d$ with $-d\pmod{2g}$.
5. Folding $d$ to $k=\min(d,2g-d)$ partitions all billiard shots into $g+1$ undirected tracks labeled $0,1,\dots,g$.
6. Each square $(r,c)$ touches tracks $\{k(r-c),k(r+c)\}$, so at most $g+1$ balls fit.
7. Placing balls at $(0,0),(0,1),\dots,(0,g)$ stays in bounds since $g\le B$, and each square owns only track $c$.

The table defines each term used in the proof.

| Term | Meaning |
| :--- | :--- |
| $A, B$ | Board spans $n - 1$ and $m - 1$ between opposite edges |
| $g$ | $\gcd(A, B)$, the shared step divisor of both spans |
| $2g$ | Modulus of the unfolded slope-$+1$ line invariant |
| $k(v)$ | $\min(v \bmod 2g, (-v) \bmod 2g)$, the track label in $[0, g]$ |
| $g + 1$ | Count of tracks and maximum non-attacking balls |

For a $4 \times 7$ board, $A = 3$, $B = 6$, $g = 3$, and $2g = 6$, so the answer is $4$.
Each cell below shows its two track labels $k(r - c) / k(r + c)$.

| Row | c=0 | c=1 | c=2 | c=3 | c=4 | c=5 | c=6 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| r=0 | **0/0** | **1/1** | **2/2** | **3/3** | 2/2 | 1/1 | 0/0 |
| r=1 | 1/1 | 0/2 | 1/3 | 2/2 | 3/1 | 2/0 | 1/1 |
| r=2 | 2/2 | 1/3 | 0/2 | 1/1 | 2/0 | 3/1 | 2/2 |
| r=3 | 3/3 | 2/2 | 1/1 | 0/0 | 1/1 | 2/2 | 3/3 |

The four bold cells on row 0 own distinct singleton tracks (`0`, `1`, `2`, `3`), proving $4$ balls fit without attacking.

The four full tracks starting from those top-row cells partition all possible shots.

- Track 0 from `(0, 0)`: `(0, 0), (0, 6), (1, 1), (1, 5), (2, 2), (2, 4), (3, 3)`
- Track 1 from `(0, 1)`: `(0, 1), (0, 5), (1, 0), (1, 2), (1, 4), (1, 6), (2, 1), (2, 3), (2, 5), (3, 2), (3, 4)`
- Track 2 from `(0, 2)`: `(0, 2), (0, 4), (1, 1), (1, 3), (1, 5), (2, 0), (2, 2), (2, 4), (2, 6), (3, 1), (3, 5)`
- Track 3 from `(0, 3)`: `(0, 3), (1, 2), (1, 4), (2, 1), (2, 5), (3, 0), (3, 6)`

Corner reflections flip both directions at once, matching the unfolded wrap-around rule with no special case.

## Code

Runtime pragmas and I/O constants disable bounds checks and fix buffer chunk sizes.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitValue = 48
```

`flushBlockBytes` keeps output memory capped at 256 KiB per flush.
`readChunkBytes` reads input in 1 MiB blocks to avoid per-line overhead.
`firstDigitValue` holds ASCII `'0'` so digit parsing subtracts a named constant.

Bulk input loading captures standard input once into a single growable string.

```nim
proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer
```

The buffer doubles whenever the remaining tail falls below one chunk size.
A non-positive `bytesRead` ends the loop cleanly even without a trailing newline.
Total time and space are linear in input byte length $B_{\text{in}}$.

The hand scanner reads one non-negative 64-bit integer without allocating token strings.

```nim
proc readNextInt(inputData: string, scanPos: var int, inputLen: int,
                 parsedValue: var int64): bool =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputLen:
    return false
  var currentValue = 0'i64
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    currentValue = currentValue * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue = currentValue
  result = true
```

Checking `inputData[scanPos] <= ' '` skips spaces, tabs, carriage returns, and blank lines.
Returning `false` at `inputLen` guards trailing whitespace at end of file.
Each byte in `inputData` is scanned at most once across the entire run.

The Euclidean loop computes the greatest common divisor of the two board spans.

```nim
proc computeGreatestCommonDivisor(firstSpan, secondSpan: int64): int64 =
  var largerValue = firstSpan
  var smallerValue = secondSpan
  while smallerValue != 0'i64:
    let remainderValue = largerValue mod smallerValue
    largerValue = smallerValue
    smallerValue = remainderValue
  result = largerValue
```

Each step replaces `(largerValue, smallerValue)` with `(smallerValue, largerValue mod smallerValue)`.
Using `int64` prevents overflow on any 64-bit positive integer span.
The loop terminates in at most $O(\log \min(\text{firstSpan}, \text{secondSpan}))$ modulo operations.

The driver pairs consecutive integers, appends each answer, and flushes output in blocks.

```nim
proc solve() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var rowCount = 0'i64
  var colCount = 0'i64
  var outputBuffer = newStringOfCap(flushBlockBytes)
  while readNextInt(inputData, scanPos, inputLen, rowCount) and
        readNextInt(inputData, scanPos, inputLen, colCount):
    let maxBalls = computeGreatestCommonDivisor(rowCount - 1'i64, colCount - 1'i64) + 1'i64
    outputBuffer.add($maxBalls)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
```

Subtracting `1'i64` converts board side counts into bounce spans before calling the divisor loop.
Calling `outputBuffer.setLen(0)` reuses the same allocation after every flush.
The final check writes any remaining tail bytes after the input loop ends.

## Complexity

Let $T$ be the number of input pairs, $M = \max(n, m)$, and $B_{\text{in}}, B_{\text{out}}$ be input and output byte lengths.
The table summarizes time and space across all phases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | $O(B_{\text{in}})$ | $O(B_{\text{in}})$ |
| Integer scanning | $O(B_{\text{in}})$ | $O(1)$ |
| Euclidean $\gcd$ per pair | $O(\log \min(n, m))$ | $O(1)$ |
| Buffered output write | $O(B_{\text{out}})$ | $O(\text{flushBlockBytes})$ |
| Total | $O(B_{\text{in}} + B_{\text{out}} + T \log M)$ | $O(B_{\text{in}} + \text{flushBlockBytes})$ |

Each pair runs in logarithmic arithmetic time instead of $O(n \cdot m)$ grid simulation.
Total runtime stays linear in the I/O volume for large batches.
