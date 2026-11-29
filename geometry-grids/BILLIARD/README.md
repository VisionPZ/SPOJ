# BILLIARD — Billiard (SPOJ)

<https://www.spoj.com/problems/BILLIARD/>

## Problem

A ball starts at the centre of an `a` by `b` table and returns there after `s` seconds. It bounces `m` times off the vertical sides and `n` times off the horizontal sides. Recover the launch angle and the initial speed from those counts.

Input: lines of five nonnegative integers `a b s m n`, terminated by `0 0 0 0 0`. Output: for every other line, the angle in degrees and the speed in inches per second, formatted to two decimals and separated by one space.

The bounds from the statement:

| Item | Bound |
|---|---|
| Values `a`, `b`, `s`, `m`, `n` | positive integers up to 10 000 |
| Input lines | until the five-zero sentinel |
| Angle range | 0 to 90 degrees inclusive |
| Judge limit | 1 s, 1536 MB |

The line count drives output size, while each line costs constant work.

The sample case:

```
100 100 1 1 1
200 100 5 3 4
201 132 48 1900 156
0 0 0 0 0
```

```
45.00 141.42
33.69 144.22
3.09 7967.81
```

Each line reports one angle and one speed.

## Idea

Unfold the bouncing path into one straight line. Imagine taping mirror tiles along each rail: every bounce becomes a straight step into the next copy of the table.

The unfolded run crosses `m` table widths horizontally and `n` table heights vertically. So its horizontal span is `m * a` and its vertical span is `n * b`. The angle is the argument of that span, and the speed is the span length divided by `s`. Each line costs one square root, one argument, and two formatted writes. Simulating bounces would follow up to 10 000 reflections per case and would still need the same trigonometry at the end.

One unfolded vector replaces the whole bounce sequence.

## Why It Works

1. Reflecting the table at a rail keeps the path straight and preserves every travel distance.
2. A crossing of a vertical rail advances the unfolded path by one width `a`. There are `m` such crossings.
3. A crossing of a horizontal rail advances the unfolded path by one height `b`. There are `n` such crossings.
4. The ball returns to its start only after those crossings, so the straight run ends at the matching point in the tiled plane.
5. Elastic collisions keep each velocity component unchanged, so the straight run has constant speed.

The terms of the formula:

| Term | Meaning |
|---|---|
| `unfoldedWidth` | horizontal run, `m * a` |
| `unfoldedHeight` | vertical run, `n * b` |
| `launchAngleDegrees` | `arctan2(unfoldedHeight, unfoldedWidth)` in degrees |
| `travelDistance` | `sqrt(unfoldedWidth * unfoldedWidth + unfoldedHeight * unfoldedHeight)` |
| `initialVelocity` | `travelDistance / s` |

One unfolded vector supplies all five terms.

For the first sample line, `a = 100`, `b = 100`, `s = 1`, `m = 1`, `n = 1`. The run is 100 inches across and 100 inches up, so the angle is 45 degrees and the distance is about 141.421 inches. One second gives a speed of 141.42 inches per second.

The same arithmetic gives 33.69 degrees and 144.22 inches per second on the second line.

## Code

**Constants and reader.** Bulk input and digit scanner live above the driver.

```nim
import math, strutils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

`scanPos` survives across calls because it is a `var` parameter. Digits become values through `int(data[pos]) - firstDigitValue`. The reader skips spaces and newlines without building token strings.

**Buffered writer.** One string absorbs all output and flushes in large blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`flushBlockBytes` is 256 KiB. Reusing the string through `setLen 0` avoids a fresh allocation per case.

**Driver.** Each input line becomes one unfolded run and one formatted result.

```nim
while true:
  let tableWidth = nextInt(inputData, scanPos)
  let tableHeight = nextInt(inputData, scanPos)
  let travelSeconds = nextInt(inputData, scanPos)
  let verticalBounceCount = nextInt(inputData, scanPos)
  let horizontalBounceCount = nextInt(inputData, scanPos)
  if tableWidth == 0 and tableHeight == 0 and travelSeconds == 0 and
     verticalBounceCount == 0 and horizontalBounceCount == 0:
    break
  let unfoldedWidth = float(verticalBounceCount * tableWidth)
  let unfoldedHeight = float(horizontalBounceCount * tableHeight)
  let launchAngleDegrees = radToDeg(arctan2(unfoldedHeight, unfoldedWidth))
  let travelDistance = sqrt(unfoldedWidth * unfoldedWidth + unfoldedHeight * unfoldedHeight)
  let initialVelocity = travelDistance / float(travelSeconds)
  appendOutput(formatFloat(launchAngleDegrees, ffDecimal, 2))
  outputBuffer.add ' '
  appendOutput(formatFloat(initialVelocity, ffDecimal, 2))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The five-zero test stops before any division. Converting the counts to float before squaring avoids integer overflow. `ffDecimal` with precision two fixes the required digits.

## Complexity

The work splits into three phases.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Per case | one square root and one argument | constant |
| Output write | one write per 256 KiB block | block buffer |

The per-case work does not depend on the bounce counts.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(total input bytes + case count) |
| Space | O(input bytes + block buffer) |

Simulating each bounce would cost O(m + n) per case, while the unfolded vector costs O(1).
