# GRIDPNT — Grid points (SPOJ)

https://www.spoj.com/problems/GRIDPNT/

## Problem

You are given a square integer grid where both coordinates run from `0` to `gridLimit`.
From a visible point `(curX, curY)` with `curY > 0`, find the next visible point `(nextX, nextY)` encountered when rotating clockwise around the origin.

A point is visible from `(0, 0)` when `gcd(x, y) = 1`.
The input starts with the test count `caseCount`.

Each remaining line holds three integers: `gridLimit`, `curX`, and `curY`.
For each query, print `nextX` and `nextY` separated by a single space.

This table lists the input bounds and judge limits from the problem statement.

| Field | Limit |
| :--- | :--- |
| Test cases `caseCount` | `< 100` |
| Grid bound `gridLimit` | `1 <= gridLimit <= 50` |
| Coordinates `curX`, `curY` | `0 <= curX, curY <= gridLimit`, `curY > 0`, `gcd(curX, curY) = 1` |
| Time limit | `9.989 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |
| Score metric | Source length |

The problem is a small constant-bound geometry task whose score rewards concise code.

Sample input:

```text
3
1 1 1
5 3 2
50 48 49
```

Sample output:

```text
1 0
5 3
49 50
```

## Idea

Think of a clock hand sweeping clockwise across the grid nails from the positive `y`-axis down to the positive `x`-axis.
The next nail it strikes after `(curX, curY)` forms a parallelogram of area `1` with the origin and `(curX, curY)`.

We find that unit-area vector `(startX, startY)` with the extended Euclidean algorithm (a division loop for linear remainders).
Then we slide it along `(curX, curY)` to the edge of `[0, gridLimit] x [0, gridLimit]`.

Generating and sorting every visible point in the grid would spend quadratic work per query.
Solving `nextX * curY - nextY * curX = 1` finds the exact neighbor directly in logarithmic steps.

## Why It Works

1. Any visible point `(curX, curY)` satisfies `gcd(curX, curY) = 1`, so integer solutions to `nextX * curY - nextY * curX = 1` exist.
2. When `curX = 0`, visibility forces `curY = 1`; the clockwise neighbor with minimum `x / y` is `(1, gridLimit)`.
3. For `curX > 0`, the extended Euclidean loop returns `startY` in `[0, curY - 1]` with `startY * curX ≡ -1 (mod curY)`.
4. Setting `startX = (1 + startY * curX) div curY` gives the base solution `(startX, startY)` inside `[1, curX] x [0, curY - 1]`.
5. Every other solution has the form `(startX + stepCount * curX, startY + stepCount * curY)` for some integer `stepCount`.
6. Choosing `stepCount = min((gridLimit - startX) div curX, (gridLimit - startY) div curY)` keeps both coordinates inside `[0, gridLimit]` and maximizes `nextY`.
7. Vectors `(curX, curY)` and `(nextX, nextY)` have determinant `1`, so they span the integer lattice. Any point strictly between them needs both positive coefficients and exceeds `gridLimit` on one axis.

This table summarizes each term in the construction.

| Term | Role |
| :--- | :--- |
| `nextX * curY - nextY * curX = 1` | Places `(nextX, nextY)` strictly clockwise with unit parallelogram area |
| `startY` | Smallest non-negative `y` solving `startY * curX ≡ -1 (mod curY)` |
| `startX` | Paired integer coordinate `(1 + startY * curX) div curY` |
| `stepX` | Maximum steps allowed by `startX + stepCount * curX <= gridLimit` |
| `stepY` | Maximum steps allowed by `startY + stepCount * curY <= gridLimit` |
| `stepCount` | Larger of zero and the smaller of `stepX` and `stepY` |

Because `(startX, startY)` already fits inside the square, `stepCount` is never negative.

Consider the sample query `gridLimit = 5`, `curX = 3`, `curY = 2`.
The Euclidean loop starts with `(prevRem, currRem) = (3, 2)` and `(prevCoeff, currCoeff) = (-1, 0)`.

This table traces every iteration of the loop for `(3, 2)`.

| Iteration | `quotient` | `(prevRem, currRem)` | `(prevCoeff, currCoeff)` |
| :--- | :--- | :--- | :--- |
| 1 | `1` | `(2, 1)` | `(0, -1)` |
| 2 | `2` | `(1, 0)` | `(-1, 2)` |

The loop finishes with `prevCoeff = -1`, so adding `curY = 2` yields `startY = 1`.
Then `startX = (1 + 1 * 3) div 2 = 2`, giving base point `(2, 1)`.

The box limits give `stepX = 1` and `stepY = 2`.
Taking the minimum gives `stepCount = 1`.
Adding one copy of `(3, 2)` yields `(nextX, nextY) = (5, 3)`.

The full clockwise order for `gridLimit = 5` confirms that `(5, 3)` follows `(3, 2)`:

```text
(0, 1), (1, 5), (1, 4), (1, 3), (2, 5), (1, 2), (3, 5),
(2, 3), (3, 4), (4, 5), (1, 1), (5, 4), (4, 3), (3, 2),
(5, 3), (2, 1), (5, 2), (3, 1), (4, 1), (5, 1), (1, 0)
```

## Code

This header disables runtime checks and enables C optimization, then names the digit offset and output block size.

```nim
{.push checks: off.}
{.passC: "-O3".}

const firstDigitCode = 48
const flushBlockBytes = 1 shl 18
```

- `firstDigitCode` turns ASCII digits into integers without helper imports.
- `flushBlockBytes` caps the output buffer at 256 KiB before writing to stdout.
- Both constants remove repeated magic literals from the main loop.

This scanner reads the next unsigned integer directly from the input buffer.

```nim
proc nextInt(buffer: string, scanPos: var int): int =
  let bufferLen = buffer.len
  while scanPos < bufferLen and (buffer[scanPos] < '0' or buffer[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < bufferLen and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitCode)
    inc scanPos
  value
```

- Skipping non-digits handles blank lines, tabs, extra spaces, and CRLF endings automatically.
- No substrings are allocated during parsing, keeping cost linear in buffer bytes.
- Because all problem inputs are non-negative, no sign check is needed.

This routine computes `startY` in `[0, curY - 1]` with the iterative extended Euclidean algorithm.

```nim
proc basePointY(curX, curY: int): int =
  var
    prevRem = curX
    currRem = curY
    prevCoeff = -1
    currCoeff = 0
  while currRem != 0:
    let quotient = prevRem div currRem
    let nextRem = prevRem - quotient * currRem
    prevRem = currRem
    currRem = nextRem
    let nextCoeff = prevCoeff - quotient * currCoeff
    prevCoeff = currCoeff
    currCoeff = nextCoeff
  if prevCoeff < 0:
    prevCoeff = prevCoeff + curY
  prevCoeff
```

- Starting `prevCoeff` at `-1` makes `prevCoeff * curX ≡ -1 (mod curY)` at exit.
- The single negative shift wraps `prevCoeff` into `[0, curY - 1]`.
- The loop runs at most `O(log(min(curX, curY)))` steps with constant extra memory.

This input stage reads all of stdin into one string before parsing begins.

```nim
var lineText = ""
var inputData = ""
while readLine(stdin, lineText):
  inputData.add lineText
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
```

- Reading once avoids per-token stream overhead across the query loop.
- Appending a newline after each line keeps tokens separated when lines lack trailing spaces.
- Total input cost is linear in the input byte count.

This loop solves each query, formats the pair into `outputBuffer`, and flushes in blocks.

```nim
for _ in 0 ..< caseCount:
  let gridLimit = nextInt(inputData, scanPos)
  let curX = nextInt(inputData, scanPos)
  let curY = nextInt(inputData, scanPos)
  var nextX = 1
  var nextY = gridLimit
  if curX > 0:
    let startY = basePointY(curX, curY)
    let startX = (1 + startY * curX) div curY
    let stepX = (gridLimit - startX) div curX
    let stepY = (gridLimit - startY) div curY
    let stepCount = min(stepX, stepY)
    nextX = startX + stepCount * curX
    nextY = startY + stepCount * curY
  outputBuffer.add $nextX
  outputBuffer.add ' '
  outputBuffer.add $nextY
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

- Initializing `(nextX, nextY) = (1, gridLimit)` handles `curX = 0` without dividing by zero.
- The two `div` bounds keep both coordinates inside `[0, gridLimit]`.
- Flushing at `flushBlockBytes` and once after the loop writes all bytes cleanly.

## Complexity

This table breaks down time and space across every phase of the program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Read input into `inputData` | `O(input bytes)` | `O(input bytes)` |
| Parse `caseCount` queries | `O(input bytes)` | `O(1)` |
| Compute next point per query | `O(log gridLimit)` | `O(1)` |
| Buffer and flush output | `O(output bytes)` | `O(flushBlockBytes)` |
| Total | `O(input bytes + caseCount * log gridLimit)` | `O(input bytes + flushBlockBytes)` |

A brute-force scan enumerating every lattice point takes `O(gridLimit^2)` per query, whereas the unit-determinant formula finishes in `O(log gridLimit)` time and constant extra space.
