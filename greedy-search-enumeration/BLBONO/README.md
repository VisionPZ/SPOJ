# BLBONO — Bono v3 (SPOJ)

<https://www.spoj.com/problems/BLBONO/>

## Problem

Several independent three-by-three boards start with some cells filled. Players take turns filling one empty cell, and any board with a full row, column, or diagonal disappears. The player with no legal move loses; decide who wins with best play.

Input begins with `T` games. Each game gives `N`, then `N` nine-character binary strings. A `1` marks a filled cell, and cell `(r, c)` is character `(r-1)×3+c`. Output one name per game: `Kang` for the first player or `Kung` for the second.

| Item | Bound |
|---|---|
| Games T | up to 1000 |
| Boards per game N | up to 1000 |
| Board cells | 9 per board |
| Total boards in one file | up to 1,000,000 |
| Input size at that maximum | about 10 MB |
| Judge limit | 1000 ms, 1536 MB |

Each board has only 512 possible states.

The sample has one empty board, two empty boards, and two partly filled boards:

```
3
1
000000000
2
000000000
000000000
2
100010000
101000000
```

The expected output is:

```
Kang
Kung
Kung
```

Two equal boards cancel, so the second and third games go to the second player.

## Idea

Treat each board like a pile in Nim: the piles add by XOR, so equal piles cancel. Compute a Grundy number for every one of the 512 board states once, at compile time, then XOR the numbers of the boards in each game. A nonzero result means the first player wins.

The board table is fixed, so the program pays for it once. Each board then costs one nine-character read and one table lookup. Replaying every possible game tree would grow exponentially, so Grundy numbers replace search.

## Why It Works

1. A board with a completed line has no legal move, so its Grundy number is zero.
2. Every other move adds one cell, so successors have a larger bit mask.
3. Scanning masks from 511 down to 0 leaves every successor value ready, and the compiler runs that scan while building the program.
4. The Mexican permutation of successor values gives the board's Grundy number.
5. Disjoint games add by XOR, and zero means the previous player wins.

| Term | Meaning |
|---|---|
| `boardMask` | nine bits describing filled cells |
| `winningLines` | the eight rows, columns, and diagonals |
| `grundyValues` | Grundy number for each mask, fixed at compile time |
| `combinedValue` | XOR of all boards in one game |

The table lists every value the program needs.

Grundy values for a few masks:

```
000000000  -> 1
100010000  -> 2
101000000  -> 2
111111111  -> 0 (already destroyed)
```

The two equal values give XOR zero, which matches the third sample game.

## Code

**Compile-time Grundy table.** A completed line ends a board. The table builder walks masks downward so every successor is ready.

```nim
const boardCellCount = 9
const stateCount = 1 shl boardCellCount
const firstDigitValue = 48
const flushBlockBytes = 1 shl 17
const readBlockBytes = 1 shl 16
const winningLines = [7, 56, 448, 73, 146, 292, 273, 84]

proc hasWinningLine(boardMask: int): bool =
  for lineMask in winningLines:
    if (boardMask and lineMask) == lineMask:
      return true
  return false

proc buildGrundyValues(): array[stateCount, int] =
  for boardMask in countdown(stateCount - 1, 0):
    if hasWinningLine(boardMask):
      result[boardMask] = 0
    else:
      var seenValues = 0
      for cellIndex in 0 .. boardCellCount - 1:
        if (boardMask and (1 shl cellIndex)) == 0:
          let nextMask = boardMask or (1 shl cellIndex)
          var nextValue = 0
          if not hasWinningLine(nextMask):
            nextValue = result[nextMask]
          seenValues = seenValues or (1 shl nextValue)
      var mexValue = 0
      while (seenValues and (1 shl mexValue)) != 0:
        mexValue += 1
      result[boardMask] = mexValue

const grundyValues = buildGrundyValues()
```

The loop visits 512 masks once.
A bit set marks each reachable Grundy value.
The lowest clear bit is the mex.
`const` moves the whole table into the binary, so startup does no work.

**Bulk input.** One buffer grows by doubling and reads the whole stream in large blocks.

```nim
proc readAllInput(): string =
  result = newString(readBlockBytes)
  var filled = 0
  while true:
    if filled == result.len:
      result.setLen(result.len * 2)
    let bytesRead = readBuffer(stdin, addr result[filled], result.len - filled)
    if bytesRead <= 0:
      break
    inc filled, bytesRead
  result.setLen(filled)
```

`readBuffer` fills a large block per call instead of one line.
Doubling the buffer keeps total copying linear.
The final `setLen` releases the unused tail.

**Scanner.** Two readers walk the buffer by pointer, so no bounds check runs per byte.

```nim
  proc nextInt(): int =
    while scanPos < inputLength and (data[scanPos] < '0' or data[scanPos] > '9'):
      inc scanPos
    var value = 0
    while scanPos < inputLength and data[scanPos] >= '0' and data[scanPos] <= '9':
      value = value * 10 + (int(data[scanPos]) - firstDigitValue)
      inc scanPos
    return value

  proc nextBoardMask(): int =
    while scanPos < inputLength and data[scanPos] != '0' and data[scanPos] != '1':
      inc scanPos
    var maskValue = 0
    if scanPos + boardCellCount <= inputLength:
      for _ in 0 .. boardCellCount - 1:
        maskValue = (maskValue shl 1) or (int(data[scanPos]) - firstDigitValue)
        inc scanPos
    else:
      while scanPos < inputLength and data[scanPos] >= '0' and data[scanPos] <= '1':
        maskValue = (maskValue shl 1) or (int(data[scanPos]) - firstDigitValue)
        inc scanPos
    return maskValue
```

The board reader consumes exactly nine bits.
A line has nine digits, so the common path copies them without a per-digit test.
It does not lose leading zeros as an integer parser would.
The tail path stops at end of input.

**Game resolution.** XOR across boards decides the winner, and names collect in a block buffer.

```nim
  let gameCount = nextInt()
  for gameIndex in 0 .. gameCount - 1:
    let boardCount = nextInt()
    var combinedValue = 0
    for boardIndex in 0 .. boardCount - 1:
      combinedValue = combinedValue xor grundyValues[nextBoardMask()]
    if combinedValue != 0:
      outputBuffer.add "Kang"
    else:
      outputBuffer.add "Kung"
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
  flushOutput()
```

Each game reads exactly `boardCount` boards.
A zero XOR hands the win to the second player.
One final flush writes all game results.

## Complexity

Precomputation is fixed at 512 states and runs at compile time, so only the input pass costs at run time.

| Phase | Time | Space |
|---|---|---|
| Grundy table | 512 masks times nine cells, at compile time | 512 integers |
| Read input | one pass over all bytes | one input buffer |
| Scan and XOR | one pass over all board strings | one integer per game |
| Output | one line per game | block buffer |

No phase depends on the product of games and boards beyond the input size.

| Measure | Big O |
|---|---|
| Time | O(512 × 9 + B + T), with B total boards |
| Space | O(B + T) |

The table lets each of up to one million boards cost one lookup, while a game-tree search would explode.
