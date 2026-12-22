# PUZZLE24 — 24-Puzzle (SPOJ)

Problem URL: https://www.spoj.com/problems/PUZZLE24/

## Problem

You receive an initial board and a target board on a 24-cell cross-shaped grid. Each board holds distinct tiles 1 to 23 and one empty cell marked 0. A legal move slides one adjacent tile into the empty cell. Report `Y` when the target board is impossible to reach, and `N` when it is reachable.

Input starts with an integer case count. Each case has two lines of 24 integers in reading order (top to bottom, left to right). The first line is the initial board, and the second line is the target board. Output prints `Y` or `N` on its own line for each case.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Board size | 24 cells (tiles 1 to 23, blank 0) |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

All tile values are unique integers from 0 to 23 with one zero per board.

Sample input and output:

```text
Input:
2
0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23
3 1 2 0 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23
0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23
3 0 2 1 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23

Output:
N
Y
```

## Idea

The eight outer cells act like dead-end parking stalls around a 4x4 courtyard. Pushing the empty cell out of every stall leaves those eight tiles fixed and turns the center into a classic 15-puzzle. Each case runs in constant time by checking the eight stalls and comparing permutation parity (even or odd swap count) against blank color change. A naive graph search over all 24 factorial states would never finish inside the time limit.

## Why It Works

1. Label the 24 cells from 0 to 23 in reading order.

```text
    0        1
 2  3  4  5  6  7
    8  9 10 11
   12 13 14 15
16 17 18 19 20 21
   22       23
```

2. Eight cells (`0, 1, 2, 7, 16, 21, 22, 23`) are leaves (cells with one neighbor). Each leaf connects to one corner of the 4x4 core (`3, 6, 17, 20`).
3. If the blank enters a leaf from its corner, it pushes the leaf tile into the corner. Its only legal next move pulls that same tile back into the leaf.
4. Normalize each board by swapping the blank out of any leaf into its corner neighbor. At most one swap occurs per board because there is one blank.
5. After normalization, the eight leaf tiles never change during any valid move sequence. If any normalized leaf differs between initial and target, the target is impossible (`Y`).
6. The remaining 16 cells form a standard 4x4 sliding puzzle. Every move slides the blank to an opposite checkerboard color and applies one transposition (single swap) to the 16-cell permutation.
7. A normalized 16-cell core is reachable if and only if its permutation parity equals the blank color parity change.

This table summarizes each term used in the parity test.

| Term | Formula | Meaning |
| --- | --- | --- |
| `permParity` | `(16 - cycleCount) and 1` | Swap count parity of the 16-cell permutation |
| `initialColor` | `((initialBlankCore shr 2) xor initialBlankCore) and 1` | Checkerboard color of the initial core blank |
| `targetColor` | `((targetBlankCore shr 2) xor targetBlankCore) and 1` | Checkerboard color of the target core blank |
| `colorParity` | `initialColor xor targetColor` | Odd when blank moves change color an odd number of times |

The target is reachable (`N`) when `permParity == colorParity` and all eight normalized leaves match.

Worked example from the sample:

- Case 1 starts with blank `0` at leaf `0`, adjacent to corner `3` holding tile `3`. Normalizing swaps them, so the eight leaves hold `[3, 1, 2, 7, 16, 21, 22, 23]`.
- Case 1 target already has blank `0` at core cell `3` and leaves `[3, 1, 2, 7, 16, 21, 22, 23]`. All 16 core cells match (`cycleCount = 16`, `permParity = 0`, `colorParity = 0`), so output is `N`.
- Case 2 starts with the same normalized leaves `[3, 1, 2, 7, 16, 21, 22, 23]`.
- Case 2 target puts blank `0` at leaf `1`, adjacent to corner `6` holding tile `6`. Normalizing swaps them, so leaf `1` holds `6` instead of `1`, and output is `Y`.

A whole-board parity check fails on a 3-cycle of leaf tiles because its global swap count is even yet leaves cannot exchange tiles.

## Code

Fixed board topology and byte constants:

```nim
const
  boardSize = 24
  coreSize = 16
  leafCount = 8
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  asciiSpace = 32
  asciiZero = 48
  asciiNine = 57
  leafIndices: array[leafCount, int] = [0, 1, 2, 7, 16, 21, 22, 23]
  leafNeighbors: array[leafCount, int] = [3, 6, 3, 6, 17, 20, 17, 20]
  coreIndices: array[coreSize, int] = [
    3, 4, 5, 6,
    8, 9, 10, 11,
    12, 13, 14, 15,
    17, 18, 19, 20
  ]
```

Each leaf index pairs with its unique corner neighbor in `leafNeighbors`. `coreIndices` lists the 16 center cells in 4x4 row-major order so shifts extract row and column. Cost is zero at runtime.

Bulk standard input reader and integer scanner:

```nim
proc readAllStdin(): string =
  var capacity = readChunkBytes
  var buffer = newString(capacity)
  var totalLength = 0
  while true:
    if totalLength == capacity:
      capacity = capacity shl 1
      buffer.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr buffer[totalLength], capacity - totalLength)
    if bytesRead <= 0:
      break
    totalLength += bytesRead
  buffer.setLen(totalLength)
  result = buffer

proc nextInt(inputData: string, scanPos: var int, inputLength: int): int =
  while scanPos < inputLength and int(inputData[scanPos]) <= asciiSpace:
    inc scanPos
  var value = 0
  while scanPos < inputLength:
    let byteVal = int(inputData[scanPos])
    if byteVal < asciiZero or byteVal > asciiNine:
      break
    value = value * 10 + (byteVal - asciiZero)
    inc scanPos
  result = value

proc hasMoreTokens(inputData: string, scanPos: var int, inputLength: int): bool =
  while scanPos < inputLength and int(inputData[scanPos]) <= asciiSpace:
    inc scanPos
  result = scanPos < inputLength
```

`readAllStdin` doubles the buffer to stay linear on large streams and loops until EOF. `nextInt` skips ASCII whitespace bytes `<= 32` and parses digits without allocating token strings. Total cost is linear in input byte length.

Leaf normalization and core parity test:

```nim
proc normalizeBlank(board: var array[boardSize, int]) =
  for leafPos in 0 ..< leafCount:
    let leafIdx = leafIndices[leafPos]
    if board[leafIdx] == 0:
      let neighborIdx = leafNeighbors[leafPos]
      swap(board[leafIdx], board[neighborIdx])
      break

proc isImpossible(initialBoard: var array[boardSize, int], targetBoard: var array[boardSize, int]): bool =
  normalizeBlank(initialBoard)
  normalizeBlank(targetBoard)
  for leafPos in 0 ..< leafCount:
    let leafIdx = leafIndices[leafPos]
    if initialBoard[leafIdx] != targetBoard[leafIdx]:
      return true
  var initialCorePos: array[boardSize, int]
  var initialBlankCore = 0
  var targetBlankCore = 0
  for coreIdx in 0 ..< coreSize:
    let boardIdx = coreIndices[coreIdx]
    let initialTile = initialBoard[boardIdx]
    initialCorePos[initialTile] = coreIdx
    if initialTile == 0:
      initialBlankCore = coreIdx
    if targetBoard[boardIdx] == 0:
      targetBlankCore = coreIdx
  var visitedMask: uint32 = 0
  var cycleCount = 0
  for startCore in 0 ..< coreSize:
    if (visitedMask and (1'u32 shl startCore)) == 0:
      inc cycleCount
      var cursor = startCore
      while (visitedMask and (1'u32 shl cursor)) == 0:
        visitedMask = visitedMask or (1'u32 shl cursor)
        let targetTile = targetBoard[coreIndices[cursor]]
        cursor = initialCorePos[targetTile]
  let permParity = (coreSize - cycleCount) and 1
  let initialColor = ((initialBlankCore shr 2) xor initialBlankCore) and 1
  let targetColor = ((targetBlankCore shr 2) xor targetBlankCore) and 1
  let colorParity = initialColor xor targetColor
  result = permParity != colorParity
```

`normalizeBlank` moves a leaf blank to its corner neighbor in at most 8 checks. `isImpossible` rejects mismatched leaves before indexing `initialCorePos`, avoiding out-of-range or foreign tiles in the cycle walk. `visitedMask` fits 16 positions in one `uint32` word, taking 16 loop steps total.

Buffered case driver:

```nim
proc main() =
  let inputData = readAllStdin()
  let inputLength = inputData.len
  var scanPos = 0
  if not hasMoreTokens(inputData, scanPos, inputLength):
    return
  let caseCount = nextInt(inputData, scanPos, inputLength)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  var initialBoard: array[boardSize, int]
  var targetBoard: array[boardSize, int]
  for caseIdx in 0 ..< caseCount:
    for cellIdx in 0 ..< boardSize:
      initialBoard[cellIdx] = nextInt(inputData, scanPos, inputLength)
    for cellIdx in 0 ..< boardSize:
      targetBoard[cellIdx] = nextInt(inputData, scanPos, inputLength)
    if isImpossible(initialBoard, targetBoard):
      outputBuffer.add 'Y'
    else:
      outputBuffer.add 'N'
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

`main` exits cleanly on empty input and reads all 48 integers per case into fixed stack arrays. `outputBuffer` flushes in 256 KiB blocks and resets with `setLen 0` to reuse memory. Output cost is two bytes per case.

## Complexity

Let $T$ be the number of test cases and $B$ be the total input byte length.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | $O(B)$ | $O(B)$ |
| Parse 48 integers per case | $O(B)$ | $O(1)$ |
| Normalize and check 8 leaves | $O(T)$ | $O(1)$ |
| Count 16-cell core cycles | $O(T)$ | $O(1)$ |
| Flush buffered output | $O(T)$ | $O(1)$ (256 KiB block) |
| Total | $O(B + T)$ | $O(B)$ |

Time and space scale linearly with input size because each board check performs bounded work. A naive state-space search explores up to $24!$ states per case, which is intractable.
