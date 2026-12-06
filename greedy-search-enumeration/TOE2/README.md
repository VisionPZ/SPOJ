# TOE2 — Tic-Tac-Toe II (SPOJ)

<https://www.spoj.com/problems/TOE2>

## Problem

Given a 3 x 3 Tic-Tac-Toe board, decide whether it is the possible final state
of a legal game where X moves first, the players alternate, and the game stops
as soon as either player gets three in a row.

The input is a single line per board: 9 characters representing the grid row by
row. Each character is `.` (empty), `X`, or `O`. The word "end" marks the
end of all cases.

| Item | Value |
|---|---|
| Boards | 1 to unbounded, one per line |
| Output | "valid" or "invalid" per board |
| Time | 206 ms |
| Memory | 1.46 MB |
| Source | 50000 B |

### Sample

```
Input:
XXXOO.XXX
XOXOXOXOX
OXOXOXOXO
XXOOOXXOX
XO.OX...X
.XXX.XOOO
OOXXXOOXO
end

Output:
invalid
valid
invalid
valid
valid
invalid
invalid
```

## Idea

Judge a board the way a referee checks a completed score sheet: count the marks
first, then check who won and whether the move order makes sense.

X plays first and marks 5 squares in a full game; O marks 4. So X either has
exactly as many marks as O (when O just played) or one more (when X just
played). Any other count is impossible. If X won, X must have just played, so
X's count must be one more than O's. If O won, both counts are equal. If nobody
won, the board must be full (9 marks) because the game only stops on a win.
Both players cannot win at the same time.

Check the 8 winning lines (3 rows, 3 columns, 2 diagonals) for each player.
Apply the rules above. One pass through the board, no backtracking.

## Why It Works

1. X moves first, so X's marks dominate O's by 0 or 1.
2. A win ends the game immediately, so the winning player must have just moved.
3. If nobody won and the board is not full, the game was still in progress,
   which is not a final state.

| Condition | Valid | Reason |
|---|---|---|
| O > X | no | X moves first, O cannot lead |
| X - O > 1 | no | Players alternate |
| Both win | no | Game ends at the first win |
| X wins and X != O + 1 | no | X moves last only when winning |
| O wins and X != O | no | O moves last only when winning |
| No winner and board not full | no | Game would continue |
| Everything else | yes | Legally reachable position |

### Worked example: `XOXOXOXOX`

```
X O X
O X O
X O X
```

X count = 5, O count = 4. No winning line for either player. Board is full.
The position is reachable: X starts, both play in turn, game ends in a draw.
Output: valid.

## Code

```c
    if (board[0] == player && board[1] == player && board[2] == player) return 1;
    if (board[3] == player && board[4] == player && board[5] == player) return 1;
    if (board[6] == player && board[7] == player && board[8] == player) return 1;
    if (board[0] == player && board[3] == player && board[6] == player) return 1;
    if (board[1] == player && board[4] == player && board[7] == player) return 1;
    if (board[2] == player && board[5] == player && board[8] == player) return 1;
    if (board[0] == player && board[4] == player && board[8] == player) return 1;
    if (board[2] == player && board[4] == player && board[6] == player) return 1;
```

Check all 8 winning lines (3 rows, 3 columns, 2 diagonals) for one player. Any
three in a row wins.

```c
        int xCount = 0, oCount = 0;
        for (int i = 0; i < 9; i++)
        {
            if (line[i] == 'X') xCount++;
            else if (line[i] == 'O') oCount++;
        }
```

Count X and O marks in one pass through the 9-char string.

```c
        int valid = 1;
        if (oCount > xCount) valid = 0;
        else if (xCount - oCount > 1) valid = 0;
        else if (xWins && oWins) valid = 0;
        else if (xWins && xCount != oCount + 1) valid = 0;
        else if (oWins && xCount != oCount) valid = 0;
        else if (!xWins && !oWins && xCount + oCount != 9) valid = 0;
```

Five rejection checks. Order matters: the earlier checks catch the common
invalid boards first.

```c
puts(valid ? "valid" : "invalid");
```

Print the verdict with a trailing newline.

## Complexity

| Phase | Lines checked | Work |
|---|---|---|
| Count marks | 9 cells | O(1) |
| Win check | 8 lines x 2 players | O(1) |
| Validity rules | 6 comparisons | O(1) |
| Total per board | — | O(1) |

Each board is a fixed 9 cells. Every rule runs in constant time. The input can
hold any number of boards and still finish within the limit.