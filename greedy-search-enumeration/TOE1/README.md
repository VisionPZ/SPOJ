# TOE1 — Tic-Tac-Toe (I) (SPOJ)

<https://www.spoj.com/problems/TOE1/>

## Problem

Given a 3x3 Tic-Tac-Toe grid, decide whether it could be reached during a valid game. Player X moves first, then O alternates. The game ends when a player gets three in a row or the board is full.

Input starts with the test count N. Each grid uses three lines of three characters each (X, O, or .). Grids are separated by blank lines. Print "yes" or "no" per grid.

| item | bound |
|---|---|
| test count N | at least 1 |
| grid characters | X, O, or . |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
2
X.O
OO.
XXX

O.X
XX.
OOO
```

Sample output:

```
yes
no
```

## Idea

Think of the game as a strict alternation: X always gets one more turn or the same turn count as O. A valid board passes three checks on the counts: X and O differ by at most one, a winner must have just played (so X needs one extra turn when X wins, and equal turns when O wins), and both cannot win at once.

## Why It Works

1. X moves first, so after any number of complete turns, X has either the same count as O or exactly one more.
2. When X wins, X just placed the winning piece, so X must have exactly one more piece than O.
3. When O wins, O just placed the winning piece, so the counts must be equal.
4. Both players cannot win in the same grid because the game ends as soon as one player wins.
5. Any grid that satisfies these rules can be reached by some valid sequence: place pieces in the order they appear (X starts, O follows), stopping when the winner emerges.

| term | meaning |
|---|---|
| `xCount` | number of X cells in the grid |
| `oCount` | number of O cells in the grid |
| `xWin` | true if X has any three-in-a-row line |
| `oWin` | true if O has any three-in-a-row line |

The rules are checked by counting cells and testing each of the eight possible winning lines.

A worked trace from the sample:

```
Grid 1: X.O / OO. / XXX
xCount=4, oCount=3
xWin=true (row 2), oWin=false
Check: 4 == 3 or 4 == 4? 4 == 3+1, passes
X wins and xCount == oCount+1 -> passes
Result: yes

Grid 2: O.X / XX. / OOO
xCount=2, oCount=4
xWin=false, oWin=true (row 2)
Check: 2 == 4 or 2 == 5? Neither -> fails
Result: no
```

## Code

**Input and scanner.** The whole input is read once and parsed one character at a time.

```nim
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextChar(data: string, pos: var int): char =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r'):
    pos += 1
  if pos >= data.len:
    return '\0'
  result = data[pos]
  pos += 1
```

Newlines between grids are skipped by the scanner.
The grid separator is handled transparently.
All nine cells of each grid are read sequentially.

**Win detection.** Eight possible lines are checked for a given player.

```nim
proc checkWin(grid: array[9, char], player: char): bool =
  let winLines = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
  for line in winLines:
    if grid[line[0]] == player and grid[line[1]] == player and grid[line[2]] == player:
      return true
  return false
```

Three rows, three columns, two diagonals.
The check runs in constant time on the 3x3 grid.

**Validation and output.** The count checks and the win checks combine into rules.

```nim
  var valid = true
  if xCount != oCount and xCount != oCount + 1:
    valid = false
  if xWin and oWin:
    valid = false
  if xWin and xCount != oCount + 1:
    valid = false
  if oWin and xCount != oCount:
    valid = false
```

Each grid produces one yes/no line.
Input is bounded, so output stays small enough for a single block write.

## Complexity

Each grid is read in constant time and checked with a constant number of tests.

| phase | time | space |
|---|---|---|
| input read | O(N * 9) per case, one pass | one input string |
| validation | constant: 8 line checks, 3 count checks | one 9-cell array |
| output | one line per case | block buffer |

| measure | Big O |
|---|---|
| time | O(N) total |
| space | O(N) input, O(1) working |

The grid is tiny, so the entire algorithm runs in microseconds per test. The only cost is reading the input.