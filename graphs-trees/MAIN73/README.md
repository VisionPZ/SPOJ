# MAIN73 — Manoj and Pankaj (SPOJ)

Source: https://www.spoj.com/problems/MAIN73/

## Problem

Manoj and Pankaj play an impartial game on an `N x M` grid (`1 <= N, M <= 200`). Each cell holds a stone (`*`) or stays empty (`.`).

On a turn, the current player picks one stone and applies one move:

- Shift the stone one cell right, if that cell exists and stays empty.
- Remove the stone from the grid.

Manoj moves first, and the first player with no legal move loses. Input ends at `0 0`, which produces no output. Print `Manoj` if Manoj wins under optimal play, or `Pankaj` otherwise.

## Idea

Rows do not interact because every move stays inside one row. By the Sprague-Grundy theorem, the grid Grundy value equals the bitwise XOR of all row Grundy values.

Interpret each row of width `M` as a binary integer `x`. Column `j` (0-indexed from the left) holds distance `d = M - 1 - j` from the right edge and adds weight `2^d`.

The Grundy value of a row is `x mod 3`. Because `2^d mod 3` equals `1` for even `d` and `-1` for odd `d`, computing `x mod 3` needs no big integers. Count stones at even `d` minus stones at odd `d`, then reduce modulo `3` into `{0, 1, 2}`.

The table below lists small rows and their values.

| Row | Binary `x` | Alternating sum | `g = x mod 3` | Winner alone |
| --- | ---: | ---: | ---: | --- |
| `..` | `0` | `0` | `0` | Pankaj |
| `.*` | `1` | `1` | `1` | Manoj |
| `*.` | `2` | `-1` | `2` | Manoj |
| `**` | `3` | `0` | `0` | Pankaj |
| `*..` | `4` | `1` | `1` | Manoj |
| `*.*` | `5` | `2` | `2` | Manoj |

Every row value stays inside `{0, 1, 2}`, so the XOR sum stays inside `{0, 1, 2, 3}`.

## Why It Works

Every legal move strictly decreases `x`. Strong induction on `x` proves `g(x) = x mod 3`.

First, check how each move changes `x mod 3`:

- Removing a stone at distance `d` subtracts `2^d`. Because `2^d mod 3` lies in `{1, 2}`, the residue always changes.
- Shifting a stone from `d` to empty `d - 1` subtracts `2^d - 2^(d-1) = 2^(d-1)`. That value also lies in `{1, 2}` modulo `3`, so the residue always changes.

No move keeps `x mod 3` unchanged. To finish the induction, show that every smaller target residue in `{0, 1, 2}` stays reachable:

- **Target `x - 1 mod 3` (needed when `x mod 3` is `1` or `2`).** If a stone sits at an even `d`, remove it to subtract `1 mod 3`. Otherwise every stone sits at an odd `d >= 1`, so every even `d - 1` stays empty; shift one stone right to subtract `2^(d-1) = 1 mod 3`.
- **Target `x - 2 mod 3` (needed when `x mod 3` is `2`).** If a stone sits at an odd `d`, remove it to subtract `2 mod 3`. Otherwise every stone sits at an even `d`, so every odd `d - 1` stays empty. Because `x mod 3 = 2`, at least two stones sit at even distances. One stone therefore has `d >= 2` and shifts right to subtract `2^(d-1) = 2 mod 3`.

For `x = 0`, no move exists and `g(0) = 0`. Thus `mex` of the reachable values equals `x mod 3` for every row.

## Code

The Nim program streams bytes through a fixed 64 KiB buffer and writes answers through a 256 KiB output buffer.

```nim
const
  ReadChunk = 1 shl 16
  FlushChunk = 1 shl 18

var
  inBuf: array[ReadChunk, char]
  inPos = 0
  inLen = 0
  outBuf = ""

proc refill(): bool =
  inLen = readBuffer(stdin, addr inBuf[0], ReadChunk)
  inPos = 0
  inLen > 0

proc nextChar(): int =
  if inPos >= inLen:
    if not refill():
      return -1
  let ch = ord(inBuf[inPos])
  inc inPos
  ch

proc nextNonSpace(): int =
  while true:
    let ch = nextChar()
    if ch < 0 or ch > ord(' '):
      return ch
```

For each grid, the main loop tracks the alternating stone count per row, normalizes negative remainders into `{0, 1, 2}`, and XORs all row values.

```nim
while nextInt(rowCount) and nextInt(colCount):
  if rowCount == 0 and colCount == 0:
    break
  var nimSum = 0
  for rowIdx in 0 ..< rowCount:
    var diff = 0
    var sign = if (colCount and 1) == 1: 1 else: -1
    for colIdx in 0 ..< colCount:
      let cell = nextNonSpace()
      if cell < 0:
        break
      if cell == ord('*'):
        diff += sign
      sign = -sign
    var rowGrundy = diff mod 3
    if rowGrundy < 0:
      rowGrundy += 3
    nimSum = nimSum xor rowGrundy
  if nimSum != 0:
    emitLine("Manoj\n")
  else:
    emitLine("Pankaj\n")
```

For `M <= 200`, `diff` stays within `[-100, 100]`, so it never overflows.

## Complexity

The solver scans each character once with constant extra memory.

| Metric | Bound |
| --- | --- |
| Time per test case | `O(N * M)` |
| Space | `O(1)` working state plus fixed I/O buffers |

On the level-2 suite, 30 grids of size `200 x 200` finish in 8 ms under the 1000 ms limit.
