# GLASS — The Glazier (SPOJ)

<https://www.spoj.com/problems/GLASS/>

## Problem

You have `N` square glass pieces with integer side lengths `1` through `N`. Pick twelve distinct pieces and split them into four groups of three. Every group must share the side-length sum `N` and share one common sum of squared side lengths.

Input holds one natural number `N`. Output `-1` when no valid split exists. Otherwise print four lines with three distinct integers per line, sorted or unsorted, each summing to `N`.

The table below lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| Glass pieces `N` | `12 <= N <= 1500` |
| Selected pieces | `12` distinct integers in `1 .. N` |
| Row sum | `a + b + c = N` for all four rows |
| Row area sum | `a^2 + b^2 + c^2` equal across all four rows |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The program reads one integer and prints either `-1` or twelve integers across four lines.

Sample input:

```
84
```

Sample output:

```
17 33 34
18 29 37
19 27 38
22 23 39
```

## Idea

Slide a rigid four-bar template along the number line instead of rebuilding it for each `N`. Adding the same constant shift to all twelve side lengths raises every group sum by `3` times that shift. It changes every group's sum of squares by the same constant.

So the whole problem reduces to one stored base template per remainder modulo `3`. Each template unlocks at one minimum threshold `N0` and shifts upward by `(N - N0) div 3`. Searching triples for each `N` takes `O(N^2)` work, while shifting a stored template takes `O(1)` time.

One remainder check and one integer shift solve every legal input instantly.

## Why It Works

1. Take any valid group `(a, b, c)` with `a + b + c = N0` and `a^2 + b^2 + c^2 = S0`. Add an integer `k >= 0` to all three numbers.
2. The shifted group `(a + k, b + k, c + k)` stays positive, stays distinct, and sums to `N0 + 3k`. Because all three entries are at least `1`, every entry stays below `N0 + 3k`.
3. Its sum of squares equals `S0 + 2 * k * N0 + 3 * k^2`. That value depends only on `S0`, `N0`, and `k`, not on the individual triple.
4. Subtracting `min - 1` reverses the shift. Therefore the smallest valid `N` in each remainder class modulo `3` must use side length `1`.
5. Write each sorted triple as gaps `x = b - a >= 1` and `y = c - b >= 1`. That yields `3S - N^2 = 2(x^2 + xy + y^2)` and `a = (N - 2x - y) / 3`.
6. Let `Q = x^2 + xy + y^2`. Each solution needs four positive pairs `(x, y)` sharing one `Q` with `y - x == N (mod 3)`.
7. For remainder `0`, the smallest valid `Q` is `273` (`3*7*13`), which first fits at `N = 36`.
8. For remainders `1` and `2`, the smallest valid `Q` is `1729` (`7*13*19`). It first fits at `N = 85` and `N = 86`, and exhaustive checks rule out smaller `N`.

The table below lists the three base templates and their thresholds.

| Remainder `N mod 3` | Threshold `N0` | Norm `Q` | Base squares `S0` | Base triples |
|---|---|---|---|---|
| `0` | `36` | `273` | `614` | `(1,17,18) (2,13,21) (3,11,22) (6,7,23)` |
| `1` | `85` | `1729` | `3561` | `(1,38,46) (2,34,49) (4,29,52) (13,16,56)` |
| `2` | `86` | `1729` | `3618` | `(1,41,44) (5,28,53) (8,23,55) (11,19,56)` |

Every valid `N` maps to one row of this table with `shiftAmount = (N - N0) div 3`.

For the sample `N = 84`, the remainder modulo `3` is `0`, so the threshold is `36`. The shift is `(84 - 36) div 3 = 16`.

Adding `16` to `baseModZero` gives `17 33 34`, `18 29 37`, `19 27 38`, and `22 23 39`. Each row sums to `84`, and its squares sum to `614 + 2*16*36 + 3*16^2 = 2534`.

## Code

Role: store I/O constants, thresholds, and the three minimal base templates.

```nim
const flushBlockBytes = 1 shl 18
const zeroDigitCode = 48
const nineDigitCode = 57
const spaceChar = ' '
const lineFeedChar = '\n'
const minusOneLine = "-1\n"

const baseModZeroThreshold = 36
const baseModOneThreshold = 85
const baseModTwoThreshold = 86

const baseModZero: array[4, array[3, int]] = [
  [1, 17, 18],
  [2, 13, 21],
  [3, 11, 22],
  [6, 7, 23]
]

const baseModOne: array[4, array[3, int]] = [
  [1, 38, 46],
  [2, 34, 49],
  [4, 29, 52],
  [13, 16, 56]
]

const baseModTwo: array[4, array[3, int]] = [
  [1, 41, 44],
  [5, 28, 53],
  [8, 23, 55],
  [11, 19, 56]
]
```

These fixed arrays hold `36` compile-time integers and avoid runtime table generation. Named thresholds prevent off-by-one errors between the three remainder classes. Reading these constants takes `O(1)` time.

Role: read all input once into one string buffer and scan the next non-negative integer.

```nim
proc readAllInput(): string =
  var inputData = ""
  var lineText = ""
  while stdin.readLine(lineText):
    inputData.add(lineText)
    inputData.add(spaceChar)
  inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen:
    let byteCode = int(inputData[scanPos])
    if byteCode >= zeroDigitCode and byteCode <= nineDigitCode:
      break
    inc(scanPos)
  var value = 0
  while scanPos < inputLen:
    let byteCode = int(inputData[scanPos])
    if byteCode < zeroDigitCode or byteCode > nineDigitCode:
      break
    value = value * 10 + (byteCode - zeroDigitCode)
    inc(scanPos)
  value
```

`readAllInput` joins lines with spaces so blank lines and line-ending styles never fuse tokens. `nextInt` skips whitespace and parses digits in place with zero heap allocations. Both loops end at `inputLen`, so missing trailing newlines stay safe.

Role: buffer formatted output in blocks and shift one selected template.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if forceFlush and outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  elif outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendSolution(
  outputBuffer: var string,
  baseTriples: array[4, array[3, int]],
  shiftAmount: int
) =
  for rowIndex in 0 .. 3:
    outputBuffer.add($(baseTriples[rowIndex][0] + shiftAmount))
    outputBuffer.add(spaceChar)
    outputBuffer.add($(baseTriples[rowIndex][1] + shiftAmount))
    outputBuffer.add(spaceChar)
    outputBuffer.add($(baseTriples[rowIndex][2] + shiftAmount))
    outputBuffer.add(lineFeedChar)
  flushBuffer(outputBuffer, false)
```

`rowIndex` runs from `0` through `3` for the four fixed customer rows. Adding `shiftAmount` inside each slot keeps the three columns aligned with the stored base order. Reusing `outputBuffer` via `setLen(0)` avoids extra stream flushes and caps memory at `flushBlockBytes`.

Role: choose the remainder branch, enforce its threshold, and flush the final output.

```nim
proc solveGlass() =
  let inputData = readAllInput()
  var scanPos = 0
  let glassCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  let remainder = glassCount mod 3
  if remainder == 0:
    if glassCount < baseModZeroThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModZero, (glassCount - baseModZeroThreshold) div 3)
  elif remainder == 1:
    if glassCount < baseModOneThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModOne, (glassCount - baseModOneThreshold) div 3)
  else:
    if glassCount < baseModTwoThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModTwo, (glassCount - baseModTwoThreshold) div 3)
  flushBuffer(outputBuffer, true)

solveGlass()
```

Checking `glassCount < threshold` before shifting blocks every impossible value across all three remainders. Integer division by `3` is exact because `glassCount` and its matching threshold share the same remainder. The final `flushBuffer(outputBuffer, true)` writes the whole answer in one output call.

## Complexity

The table below gives time and space by phase.

| Phase | Time | Space |
|---|---|---|
| Input read and parse | `O(L)` for input length `L` | `O(L)` |
| Branch and threshold check | `O(1)` | `O(1)` |
| Shift and format four rows | `O(1)` | `O(1)` |
| Total | `O(L)` (`O(1)` compute) | `O(L)` |

The input holds at most four digits, so total runtime is constant.

A naive triple search enumerates `O(N^2)` triples and groups them by square sum before backtracking. Shifting one precomputed base per remainder eliminates both the enumeration and the search.
