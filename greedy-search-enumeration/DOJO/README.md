# DOJO — With a Pit of Death (SPOJ)

<https://www.spoj.com/problems/DOJO/>

## Problem

A dojo is a rectangle of floor tiles with one square pit removed. Decide whether the remaining floor can be covered exactly by tatami mats that each span two adjacent tiles.

Each test case gives four integers: `n`, `m`, `i`, `j`. They are the row count, column count, pit row, and pit column. The pit sits at row `i`, column `j`. Print `Possible.` when a covering exists, otherwise `Impossible.`, one line per case in input order. The judge ignores extra whitespace.

| item | bound |
|---|---|
| test cases T | 1 to 1000 |
| rows n | 1 to 32 |
| columns m | 1 to 10^2000 |
| pit row i | 1 to n |
| pit column j | 1 to m |
| judge limit | 1000 ms, 1536 MB |

The column count and pit column can reach 10^2000, so the program reads only their parity.

Sample input:

```
2
3 3 2 2
3 3 1 2
```

Sample output:

```
Possible.
Impossible.
```

## Idea

Color the floor like a chessboard, and notice that every mat covers one tile of each shade, like pairing black and white socks. A covering is possible exactly when the pit removes the extra black tile of an odd-by-odd floor.

The whole decision is three parity tests. Read the parity of the row count, the parity of the column count, and the parity of the pit row plus the pit column. Answer `Possible.` when both dimensions are odd and the pit sits on a black tile.

The column count and pit column reach 2000 digits, so the scanner keeps only the last digit of each and never builds a machine integer. A tiling search tries many placements per case, and an `int` conversion overflows on 2000 digits.

## Why It Works

1. Every mat covers two adjacent tiles, one black and one white.
2. A complete covering needs equal counts of both shades.
3. An even-area floor leaves an odd number of tiles after the pit, so no covering exists.
4. On an odd-by-odd floor one shade has one extra tile, so the pit must remove that shade.
5. With row 1 and column 1 black, tile (`i`, `j`) is black exactly when `i + j` is even.
6. When both dimensions are odd and the pit is black, a covering always exists. An odd pit row splits the pit column into two even segments, and both side rectangles have even width. An even pit row leaves a 3 by 3 ring around the pit, and the four remaining rectangles each have an even side.
7. Only parities enter the decision, so the last digit is enough.

| term | meaning |
|---|---|
| `rowParity` | parity of the row count n |
| `columnParity` | parity of the column count m |
| `pitRowParity` | parity of the pit row i |
| `pitColumnParity` | parity of the pit column j |

The term table lists every value used by the decision.

A script-traced example for the first sample case:

| step | value |
|---|---|
| dimensions | 3 rows, 3 columns, both odd |
| pit | row 2, column 2 |
| parity sum | 2 + 2 = 4, even, so the pit is black |
| verdict | `Possible.` |

The same trace with a 2000-digit column count works digit by digit. The last digit of 10^2000 − 1 is 9, so the column parity is odd, and `Possible.` is printed without any big-integer arithmetic.

## Code

**Input and output helpers.** The reader consumes stdin once, and the writer flushes in large blocks.

```nim
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`nextInt` reads the small test count.
`appendOutput` flushes at `flushBlockBytes` and keeps the rest buffered.
The input is read once into `inputData`.

**Parity scanner.** A long decimal number is reduced to its last digit while the digits are scanned.

```nim
proc nextParity(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var lastDigit = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    lastDigit = int(data[pos]) - 48
    pos += 1
  return lastDigit and 1
```

The first loop skips separators.
The second loop walks every digit but stores only `lastDigit`.
The return value is 0 or 1, so 2000-digit input cannot overflow.

**Case loop.** Each case reduces to three modulo-2 tests.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let rowParity = nextParity(inputData, scanPos)
  let columnParity = nextParity(inputData, scanPos)
  let pitRowParity = nextParity(inputData, scanPos)
  let pitColumnParity = nextParity(inputData, scanPos)
  if rowParity == 1 and columnParity == 1 and (pitRowParity + pitColumnParity) mod 2 == 0:
    appendOutput("Possible.\n")
  else:
    appendOutput("Impossible.\n")
```

The loop reads exactly four numbers per case.
All four go through `nextParity`, so no input length matters.
One line is appended per case and the final flush happens after the loop.

## Complexity

Each case reads four numbers and performs a fixed number of parity checks.

| phase | time | space |
|---|---|---|
| input read | one pass over stdin bytes | one input string |
| parity tests | one digit scan per input number | two integers |
| output | one buffered write per block | one output string |

The phase table shows that only the digit count of the input affects the runtime.

| measure | Big O |
|---|---|
| time | O(total input bytes) |
| space | O(total input bytes) |

A mat-placement search would explore exponentially many layouts, and a 64-bit conversion of a 2000-digit column would overflow.
