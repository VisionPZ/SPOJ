# GARBAGE — Garbage Collection (SPOJ)

<https://www.spoj.com/problems/GARBAGE/>

## Problem

A cleaning robot enters an R by C office grid at the top-left cubicle, must empty every cubicle's trash can, and leaves through the same door; report the minimum total seconds.

The input is a sequence of lines, each holding R and C, ended by the line `-1 -1`. For each pair print one integer: the minimum time for the whole tour.

Entering and leaving cost 26 seconds each, emptying one can costs 13 seconds, and one step to a side-neighbor costs 38 seconds.

| Item | Bound |
|---|---|
| Rows R | 1 to 100 |
| Columns C | 1 to 100 |
| Test cases | until the `-1 -1` line |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The grid is small, so the work is the closed-form count, not a search.

The sample input:

```
4 2
3 3
-1 -1
```

The sample output:

```
460
549
```

## Idea

The tour is a walk around a grid: every step costs time, and the only choice is how many steps to take. Each cubicle needs one emptying, and the door costs the same on every tour, so both are fixed.

The aha moment: a closed walk on a grid alternates colors like a checkerboard. Its length is therefore even, and it is at least the number of cells. When a cycle can cover every cell exactly once, that bound is reached. Otherwise one extra step is enough.

The naive way searches tours with a bitmask DP over visited cells. That costs exponential time in the cell count, while the count below is constant time per case.

Takeaway: minimize steps, then the rest is arithmetic.

## Why It Works

1. Emptying every can costs `13 * R * C` seconds, once per cell.
2. The door costs 26 seconds on entry and 26 on exit, so 52 seconds always.
3. A tour with S steps costs `38 * S` seconds, so only S matters.
4. S is at least the cell count, since every cell is visited.
5. The grid is bipartite, so every closed walk has even length.
6. If one side has even length and both sides exceed one, a Hamiltonian cycle covers every cell once, giving S equal to the cell count.
7. If both sides are odd, no Hamiltonian cycle exists, so S is at least cell count plus one, and a tour of that length exists.
8. A single row or column is a path, so the robot walks to the far end and back, giving `2 * (longSide - 1)` steps.

The main terms:

| Term | Meaning |
|---|---|
| `cells` | `rows * cols`, the number of cubicles |
| `moves` | minimum steps of the closed tour |
| `52` | `26 + 26`, the door |
| `13 * cells` | emptying every can |
| `38 * moves` | walking |

The total is `52 + 13 * cells + 38 * moves`.

A script trace for four shapes:

```
grid 4x2: cells=8 moves=8 total=52+13*8+38*8=460
grid 3x3: cells=9 moves=10 total=52+13*9+38*10=549
grid 3x4: cells=12 moves=12 total=52+13*12+38*12=664
grid 1x5: cells=5 moves=8 total=52+13*5+38*8=421
```

The first two rows are the statement sample, so the count reproduces 460 and 549.

## Code

**Bulk read.** One buffer holds the whole stream.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

Reading once avoids a syscall per line, and the added space keeps tokens apart.

**Integer scan.** The scanner walks the buffer by index.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

The sign branch handles the `-1 -1` terminator, and the loop costs one pass.

**Tour length.** The closed form for the minimum steps.

```nim
proc minimumMoves(rows, cols: int): int =
  if rows == 1 or cols == 1:
    let longSide = if rows > cols: rows else: cols
    result = 2 * (longSide - 1)
  else:
    let cells = rows * cols
    result = if cells mod 2 == 0: cells else: cells + 1
```

A line has no cycle, so it pays the double walk. A rectangle with even cell count has a Hamiltonian cycle. An odd cell count forces one extra step.

**Main loop.** Read pairs until the terminator, then write once.

```nim
while true:
  let rows = nextInt()
  let cols = nextInt()
  if rows == -1 and cols == -1:
    break
  let totalSeconds = 52 + 13 * rows * cols + 38 * minimumMoves(rows, cols)
  outputBuffer.add $totalSeconds
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The buffer collects every answer line and flushes in one write at exit.

## Complexity

Every phase in one table:

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Per case | `O(1)` | `O(1)` |
| Output | `O(cases)` | `O(cases)` |

Each case costs a constant number of arithmetic operations.

| Measure | Big O |
|---|---|
| Time | `O(total input)` |
| Space | `O(total input)` |

A search over tours is exponential in the cell count, while this count is linear in the input.
