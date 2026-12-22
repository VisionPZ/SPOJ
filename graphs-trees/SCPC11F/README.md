# SCPC11F — GO (SPOJ)

https://www.spoj.com/problems/SCPC11F/

## Problem

Two players place black and white stones on an `n x n` Go board.
Two grid points are adjacent when their Manhattan distance equals 1.

A connected region of empty points belongs to one player if all adjacent stones share that player's color.
Regions adjacent to both colors are neutral and add zero points to either player.
Each player's score is the count of empty points in that player's territory.

Input contains multiple test cases, each starting with `n`, `b`, and `w`.
The next lines list `b` black stone pairs and `w` white stone pairs using 1-based `(row, col)` coordinates.

When `b` or `w` is zero, that line of coordinates is omitted.
A single `0` ends the input.

For each case, print `White wins by d`, `Black wins by d`, or `Draw`.

| Item | Value |
| --- | --- |
| Board size `n` | 1 to 19 |
| Stone counts `b, w` | `b >= 0`, `w >= 0`, `1 <= b + w <= n^2` |
| Coordinates `r, c` | 1 to `n`, all distinct |
| Time limit | 2000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
1 1 0
1 1
2 0 1
1 1
5 12 4
1 1 1 2 1 3 2 1 2 3 3 1 3 3 4 1 4 3 5 1 5 2 5 3
1 4 2 4 3 4 3 5
0
```

Sample output:

```
Draw
White wins by 3
Black wins by 1
```

## Idea

Each empty connected region works like a fenced yard on the grid.
Walk the yard with breadth-first search (BFS) and record which fence colors you touch.
One color gives the whole yard to that color; two colors make it neutral.

Use a flat array of at most 361 cells and a stamp counter instead of clearing the visited array.
Read input in 256 KB chunks and buffer output in 256 KB blocks to keep I/O fast across many test cases.

## Why It Works

1. Every board has `1 <= n <= 19`, so `cellCount = n * n` never exceeds `361`.
2. Each stone gets stored as `blackStone` (`1`) or `whiteStone` (`2`) inside the flat `board` array.
   When a BFS hits a stone, `touchMask = touchMask or int(neighborState)` sets bit 0 for black and bit 1 for white.
3. Because the grid is connected and `b + w >= 1`, every empty region touches at least one stone.
   After BFS completes, `touchMask` equals `1` (black only), `2` (white only), or `3` (both colors).
4. Checking all four orthogonal neighbors enforces Manhattan distance 1.
   Diagonal stones never split or taint a region directly.
5. Recording each placed index in `stonePositions` lets the solver reset `board` in `b + w` writes after each case.
   Incrementing `visitStamp` marks unvisited cells in constant time until the stamp approaches `1000000000`.
6. Token-based scanning skips spaces, tabs, blank lines, and line breaks.
   It handles omitted coordinate lines for `b = 0` or `w = 0` without special cases.

| Term | Meaning |
| --- | --- |
| `board` | Flat array storing empty (`0`), black (`1`), or white (`2`) per cell |
| `visited` | Stamp array preventing repeat visits during BFS |
| `visitStamp` | Current case stamp incremented once per board |
| `stonePositions` | Indices of stones placed in the current case for fast cleanup |
| `bfsQueue` | Preallocated queue holding active empty cells |
| `touchMask` | Bitmask of stone colors adjacent to the current empty region |
| `regionSize` | Number of empty cells inside the current region |

Consider the three sample cases:

- Case 1 (`n = 1, b = 1, w = 0`): one black stone fills the board, so both scores are `0` (`Draw`).
- Case 2 (`n = 2, b = 0, w = 1`): three empty cells connect and touch only white (`White wins by 3`).
- Case 3 (`n = 5, b = 12, w = 4`): the board looks like this.

```
B B B W .
B . B W .
B . B W W
B . B . .
B B B . .
```

| Empty Region | Size | `touchMask` | Owner |
| --- | --- | --- | --- |
| `(1,5), (2,5)` | 2 | 2 | White |
| `(2,2), (3,2), (4,2)` | 3 | 1 | Black |
| `(4,4), (4,5), (5,4), (5,5)` | 4 | 3 | Neutral |

Black scores `3` and white scores `2`, so the output is `Black wins by 1`.

## Code

The file [solution.nim](solution.nim) implements the full solver in Nim without comments.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxBoardDim = 19
  maxBoardCells = maxBoardDim * maxBoardDim
  digitZeroCode = 48
  digitNineCode = 57
  whitespaceLimit = 32
  emptyCell = 0'u8
  blackStone = 1'u8
  whiteStone = 2'u8
  touchBlackMask = 1
  touchWhiteMask = 2
  stampResetLimit = 1000000000'i32

type
  FastReader = object
    buffer: array[readChunkBytes, char]
    pos: int
    length: int
    eofReached: bool

var
  reader: FastReader
  board: array[maxBoardCells, uint8]
  visited: array[maxBoardCells, int32]
  stonePositions: array[maxBoardCells, int]
  bfsQueue: array[maxBoardCells, int]
  visitStamp: int32 = 0

proc nextByte(): int {.inline.} =
  if reader.pos >= reader.length:
    if reader.eofReached:
      return -1
    reader.length = readBuffer(stdin, addr reader.buffer[0], readChunkBytes)
    reader.pos = 0
    if reader.length <= 0:
      reader.eofReached = true
      return -1
  result = ord(reader.buffer[reader.pos])
  inc reader.pos

proc readNextInt(parsedValue: var int): bool {.inline.} =
  var byteValue = nextByte()
  while byteValue >= 0 and byteValue <= whitespaceLimit:
    byteValue = nextByte()
  if byteValue < 0:
    return false
  var accumulator = 0
  while byteValue >= digitZeroCode and byteValue <= digitNineCode:
    accumulator = accumulator * 10 + (byteValue - digitZeroCode)
    byteValue = nextByte()
  parsedValue = accumulator
  return true

proc appendInt(outputBuffer: var string; value: int) {.inline.} =
  if value == 0:
    outputBuffer.add('0')
    return
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = char(digitZeroCode + (remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  for index in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[index])

proc solveCase(boardDim, blackCount, whiteCount: int; outputBuffer: var string) =
  var placedCount = 0
  var stoneRow = 0
  var stoneCol = 0
  for blackIndex in 0 ..< blackCount:
    discard readNextInt(stoneRow)
    discard readNextInt(stoneCol)
    let flatIndex = (stoneRow - 1) * boardDim + (stoneCol - 1)
    board[flatIndex] = blackStone
    stonePositions[placedCount] = flatIndex
    inc placedCount
  for whiteIndex in 0 ..< whiteCount:
    discard readNextInt(stoneRow)
    discard readNextInt(stoneCol)
    let flatIndex = (stoneRow - 1) * boardDim + (stoneCol - 1)
    board[flatIndex] = whiteStone
    stonePositions[placedCount] = flatIndex
    inc placedCount
  let cellCount = boardDim * boardDim
  inc visitStamp
  if visitStamp >= stampResetLimit:
    for clearIndex in 0 ..< maxBoardCells:
      visited[clearIndex] = 0'i32
    visitStamp = 1'i32
  var blackScore = 0
  var whiteScore = 0
  for startIndex in 0 ..< cellCount:
    if board[startIndex] != emptyCell or visited[startIndex] == visitStamp:
      continue
    var head = 0
    var tail = 1
    bfsQueue[0] = startIndex
    visited[startIndex] = visitStamp
    var regionSize = 0
    var touchMask = 0
    while head < tail:
      let currentIndex = bfsQueue[head]
      inc head
      inc regionSize
      let currentRow = currentIndex div boardDim
      let currentCol = currentIndex mod boardDim
      if currentRow > 0:
        let neighborIndex = currentIndex - boardDim
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentRow + 1 < boardDim:
        let neighborIndex = currentIndex + boardDim
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentCol > 0:
        let neighborIndex = currentIndex - 1
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentCol + 1 < boardDim:
        let neighborIndex = currentIndex + 1
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
    if touchMask == touchBlackMask:
      blackScore += regionSize
    elif touchMask == touchWhiteMask:
      whiteScore += regionSize
  for stoneIndex in 0 ..< placedCount:
    board[stonePositions[stoneIndex]] = emptyCell
  if whiteScore > blackScore:
    outputBuffer.add("White wins by ")
    appendInt(outputBuffer, whiteScore - blackScore)
    outputBuffer.add('\n')
  elif blackScore > whiteScore:
    outputBuffer.add("Black wins by ")
    appendInt(outputBuffer, blackScore - whiteScore)
    outputBuffer.add('\n')
  else:
    outputBuffer.add("Draw\n")

proc main() =
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var boardDim = 0
  var blackCount = 0
  var whiteCount = 0
  while readNextInt(boardDim):
    if boardDim == 0:
      break
    discard readNextInt(blackCount)
    discard readNextInt(whiteCount)
    solveCase(boardDim, blackCount, whiteCount, outputBuffer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

## Complexity

Let `n` be the board dimension and `T` be the number of test cases.
Each cell is placed at most once, visited at most once in BFS, and checked across at most four neighbors.

| Measure | Cost |
| --- | --- |
| Time per case | `O(n^2)` (at most `361` cells) |
| Total time | `O(sum n^2)` plus linear input and output scanning |
| Working memory | `O(max n^2)` plus fixed 256 KB read and write buffers |
