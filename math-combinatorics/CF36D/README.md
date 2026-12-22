# CF36D — New Game with a Chess Piece (SPOJ)

<https://www.spoj.com/problems/CF36D/>

## Problem

A chess piece starts in the upper-left corner of a board with `n` rows and `m` columns. On a turn a player moves it one square right, one square down, or `k` squares diagonally down-right. The player who cannot move loses. For each board, decide whether the first player wins.

Input: the first line holds `t`. Each of the next `t` lines holds `k n m`. Output: one line per board, `+` when the first player wins and `-` otherwise.

| Item | Bound |
|---|---|
| Boards `t` | 1 to 20202 |
| Jump `k` | 1 to 10^9 |
| Rows `n` | 1 to 10^9 |
| Columns `m` | 1 to 10^9 |
| Judge limits | 1 s, 1536 MB, 50000 B source |

The sample input:

```
10
1 1 1
1 2 1
2 1 2
2 2 2
1 3 2
2 3 2
3 1 3
3 2 3
3 3 3
4 3 3
```

The sample output:

```
-
+
+
-
+
+
-
+
-
-
```

## Idea

Count the moves still available, not the squares. A board is a pair of piles: `a = n - 1` steps down and `b = m - 1` steps right. Each turn takes one from either pile, or `k` from both.

Think of two stacks of coins. A turn removes one coin from one stack, or `k` coins from both stacks. Without the double removal, a position loses exactly when both stacks have the same parity. The double removal makes the pattern repeat every `k + 1` levels of the smaller stack. It also flips the parity role once per block.

The algorithm is a closed form. Let `q = min(a, b)` and `d = |a - b|`. Also let `g = q div (k + 1)` and `r = q mod (k + 1)`. For `k = 1` the position loses when `a` and `b` are both even. Otherwise `r == k` is always a win, and the position loses exactly when `d mod 2 == g mod 2`.

Each board costs `O(1)`. A board-by-board dynamic program costs `O(n * m)`, up to 10^18 cells at the stated maximum.

The takeaway: the game is a parity game in disguise, with one block of `k + 1` levels per round.

## Why It Works

1. Every move lowers `a + b`: right or down by one, diagonal by `2k`. The game is finite and ends at `(0, 0)`.
2. A position is losing when every move gives the opponent a winning position. It is winning when one move gives the opponent a losing position.
3. When `min(a, b) < k` the diagonal can never be played, since the smaller pile only shrinks. The piles are then independent counters, and the position loses exactly when `a` and `b` share parity.
4. Write `q = g * (k + 1) + r`. A move on the larger pile keeps `q` and flips `d`. A move on the smaller pile lowers `q` by one. A diagonal move lowers `q` by `k`, which raises `r` by one modulo `k + 1`.
5. The residue `r = k` is always winning. The next block boundary is one step away, and the mover picks the move type that lands in a losing position.
6. Away from `r = k`, each block of `k + 1` levels acts as one round. `g` counts rounds and `d` counts spare steps. A diagonal move spends one round and keeps `d`, while a move on the larger pile spends one spare step.
7. Induction on `a + b` proves the rule. No move connects two positions that satisfy it. Every position that fails it has a move to one that satisfies it.

The quantities in the rule:

| Term | Meaning |
|---|---|
| `a` | steps down still available, `n - 1` |
| `b` | steps right still available, `m - 1` |
| `q` | smaller pile, `min(a, b)` |
| `d` | pile difference, `|a - b|` |
| `g` | completed blocks, `q div (k + 1)` |
| `r` | position inside its block, `q mod (k + 1)` |

The table names each value that the decision uses.

A generated trace of the rule against a full board search:

| k | n | m | a | b | q | d | g | r | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 5 | 5 | 4 | 4 | 4 | 0 | 1 | 1 | + |
| 2 | 5 | 6 | 4 | 5 | 4 | 1 | 1 | 1 | - |
| 2 | 3 | 3 | 2 | 2 | 2 | 0 | 0 | 2 | + |
| 3 | 4 | 7 | 3 | 6 | 3 | 3 | 0 | 3 | + |
| 1 | 3 | 2 | 2 | 1 | 1 | 1 | 0 | 1 | + |

Every verdict matches the board search. The second row loses because `d` and `g` share parity, while the first row wins because they differ.

## Code

**Input.** The whole stream is read once into one buffer, one line at a time.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

The buffer costs `O(input bytes)` and every later read is an index into it.

**Integer scan.** A hand scanner walks the buffer and skips any separator.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

It allocates nothing and accepts spaces, tabs, `CRLF` and blank lines.

**Decision.** The closed form for one board.

```nim
proc firstPlayerWins(jump, rows, cols: int): bool =
  let downSteps = rows - 1
  let rightSteps = cols - 1
  if jump == 1:
    return (downSteps mod 2 == 1) or (rightSteps mod 2 == 1)
  let shorter = min(downSteps, rightSteps)
  let gap = abs(downSteps - rightSteps)
  let residue = shorter mod (jump + 1)
  if residue == jump:
    return true
  let blockIndex = shorter div (jump + 1)
  return (gap mod 2) != (blockIndex mod 2)
```

The `k = 1` branch is separate because its losing set is "both piles even", not the block rule. The rest is three divisions and two parity tests.

**Output.** One character per board, flushed in blocks.

```nim
for _ in 0..<caseCount:
  let jump = nextInt()
  let rows = nextInt()
  let cols = nextInt()
  if firstPlayerWins(jump, rows, cols):
    outputBuffer.add '+'
  else:
    outputBuffer.add '-'
  outputBuffer.add '\n'
  if outputBuffer.len > 65536:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The block flush caps the buffer at 64 KiB, and the final write empties it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Scan | `O(input bytes)` | `O(1)` |
| Decide per board | `O(1)` | `O(1)` |
| Output | `O(t)` | `O(t)` |

The table shows one constant-cost decision per board.

| Measure | Big O |
|---|---|
| Time | `O(t)` |
| Space | `O(t)` |

A board-by-board dynamic program would cost `O(n * m)` per board. That is hopeless at 10^9 rows and columns, so the closed form removes the board from the computation.
