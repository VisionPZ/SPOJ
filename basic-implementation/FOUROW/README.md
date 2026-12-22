# FOUROW — Four in a row (SPOJ)

Source: <https://www.spoj.com/problems/FOUROW/>

## Problem

Each test case gives a sequence of digits from `1` to `7` for a Connect Four game on a 6-row by 7-column grid. Players alternate dropping chips (`x` first, `o` second) into the lowest open row of the chosen column. A game is invalid if a move occurs after a win or puts a seventh chip into any column.

Report one of five status lines for every game: invalid, draw (42 valid moves with no winner), first player win, second player win, or unfinished. For any winning game, also print the non-empty rows from top to bottom between two `-------` border lines. Every cell belonging to any winning line of four or more chips uses uppercase `X` or `O`.

## Idea

Simulate each game on a fixed 6-by-7 character board (`board`), a boolean winning mask (`winMark`), and a 7-element column height array (`colHeight`). Process digits `'1'` through `'7'` directly while reading up to the newline or end of input. Skip non-digit characters such as spaces, tabs, and carriage returns.

Flag `invalidGame = true` if the game is invalid, already has a winner, or targets a full column (`colHeight[col] >= 6`). Continue scanning to the end of the line. Otherwise drop the current player's chip and check all four axes through the placed cell for a win.

```nim
proc hasFourThrough(board: array[6, array[7, char]], row, col: int, player: char): bool =
  for d in 0..3:
    let dr = DirR[d]
    let dc = DirC[d]
    var count = 1
    var nr = row + dr
    var nc = col + dc
    while nr >= 0 and nr <= 5 and nc >= 0 and nc <= 6 and board[nr][nc] == player:
      inc count
      nr += dr
      nc += dc
    nr = row - dr
    nc = col - dc
    while nr >= 0 and nr <= 5 and nc >= 0 and nc <= 6 and board[nr][nc] == player:
      inc count
      nr -= dr
      nc -= dc
    if count >= 4:
      return true
  return false
```

When a valid game has a winner, scan every board cell across the four base directions. Mark every contiguous 4-cell segment belonging to `winner`. Overlapping 4-cell segments automatically cover runs of five, six, or seven chips as well as multiple intersecting winning lines.

```nim
    for r in 0..5:
      for c in 0..6:
        if board[r][c] == winner:
          for d in 0..3:
            let dr = DirR[d]
            let dc = DirC[d]
            let endR = r + 3 * dr
            let endC = c + 3 * dc
            if endR >= 0 and endR <= 5 and endC >= 0 and endC <= 6:
              if board[r + dr][c + dc] == winner and
                 board[r + 2 * dr][c + 2 * dc] == winner and
                 board[endR][endC] == winner:
                winMark[r][c] = true
                winMark[r + dr][c + dc] = true
                winMark[r + 2 * dr][c + 2 * dc] = true
                winMark[endR][endC] = true
```

## Why It Works

Before any winning move, the board contains no four-in-a-row line. Any newly created winning line must pass through the latest placed cell `(row, col)`. Checking all four axes from `(row, col)` therefore catches the exact first winning turn without missing any direction.

Tracking `winner` separately from the move loop catches illegal post-win moves immediately. Checking `colHeight[col] >= 6` catches overflowing columns before indexing `board`. Because the loop continues to `\n` even after setting `invalidGame = true`, input synchronization stays intact for the next game.

Marking winning cells across every 4-cell segment of `winner` guarantees complete uppercase coverage. A run of length `L >= 4` decomposes into `L - 3` overlapping length-4 segments whose union contains all `L` chips. Separate or intersecting winning lines each contain at least one length-4 segment, so the pass marks all of them.

The output loop inspects rows from `5` down to `0` and skips any row with only spaces. Each printed row emits seven exact characters between `-------` delimiters, preserving trailing spaces.

## Code

The full Nim 0.19.4 implementation lives in [solution.nim](solution.nim). The main loop parses `t`, reads each game label up to `:`, and calls `solveGame`. It flushes a 256 KiB output buffer once at the end.

```nim
proc main() =
  readInput()
  let testCount = readFirstInt()
  for tc in 1..testCount:
    while pos < totalLen and inputData[pos] != '#':
      inc pos
    var gameNum = tc
    if pos < totalLen and inputData[pos] == '#':
      inc pos
      while pos < totalLen and (inputData[pos] == ' ' or inputData[pos] == '\t'):
        inc pos
      if pos < totalLen and inputData[pos] >= '0' and inputData[pos] <= '9':
        gameNum = 0
        while pos < totalLen and inputData[pos] >= '0' and inputData[pos] <= '9':
          gameNum = gameNum * 10 + (ord(inputData[pos]) - ord('0'))
          inc pos
    while pos < totalLen and inputData[pos] != ':':
      inc pos
    if pos < totalLen and inputData[pos] == ':':
      inc pos
    solveGame(gameNum)
  flushOutput()
```

## Complexity

The table below summarizes runtime and memory costs per game and across the whole input file.

| Metric | Bound | Notes |
| --- | --- | --- |
| Time per move | `O(1)` | Checks at most four axes over a 6-by-7 grid |
| Time per winning mark pass | `O(1)` | Scans `6 * 7 * 4 = 168` fixed checks |
| Total time | `O(N)` | Linear in total input byte length `N` |
| Auxiliary space | `O(1)` | Fixed board, mask, and height arrays plus I/O buffers |

Every test case uses constant work and constant board memory, so the runtime stays well under the 200 ms limit.
