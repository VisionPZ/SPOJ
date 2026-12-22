# PACKRECT — Packing Rectangles (SPOJ)

https://www.spoj.com/problems/PACKRECT/

## Problem

Four axis-aligned rectangles are given by their side lengths. Find every smallest enclosing rectangle (by area) that fits all four without overlap, allowing 90-degree rotations.

Input contains four lines, each with two space-separated positive integers between 1 and 50. Output prints the minimum area on the first line, followed by every distinct enclosing pair `p q` with `p <= q` sorted by ascending `p`.

The table summarizes the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Rectangle count | `4` |
| Side lengths | `1 <= w, h <= 50` |
| Minimum area | `4 <= area <= 10000` |
| Time / Memory / Source | `0.100s-1s` / `1536 MB` / `50000 B` |

Every input has a valid packing in at most `100 x 100`.

Sample input:

```text
1 2
2 3
3 4
4 5
```

Sample output:

```text
40
4 10
5 8
```

## Idea

Think of arranging four tiles inside a tight picture frame by pushing every tile against the outer walls. This program enumerates all 24 permutations and 16 rotations, then evaluates five closed-form layout templates at constant cost per tuple.

A naive coordinate search places tiles across a 2D grid and backtracks over overlapping states. Checking the five templates tests all 384 oriented permutations directly with zero backtracking.

## Why It Works

1. Any non-overlapping packing of four rectangles separates along a straight cut (guillotine cut) or forms a four-corner pinwheel.
2. Three-plus-one cuts reduce to a row of four, three over one, or two over one beside the fourth rectangle.
3. Two-plus-two cuts reduce to a flanked stack or a four-corner arrangement.
4. Four-corner placement puts `0` bottom-left, `1` bottom-right, `2` top-left, and `3` top-right inside `[0, W] x [0, H]`.
5. Setting `H = max(h0 + h2, h1 + h3)` keeps vertical pairs disjoint, while diagonal guards widen `W` when opposite corners overlap vertically.
6. Every valid packing has `W * H` at most the smallest template area, because permuting the tiles matches any taller diagonal split.
7. Normalizing each box to `(min(W, H), max(W, H))` prevents duplicate swapped outputs.
8. Storing distinct minimum-area short sides in `bestWidths` lets `minArea div shortSide` recover each matching long side.

The table maps each layout term to its geometric meaning.

| Term | Meaning |
| --- | --- |
| `permTable` | All 24 orderings of the four input rectangles |
| `rotMask` | 4-bit mask selecting whether each slot rotates 90 degrees |
| `cornerHeight` | Minimum height `max(h0 + h2, h1 + h3)` for vertical corner pairs |
| `cornerWidth` | Minimum width keeping horizontal and vertically overlapping diagonal pairs disjoint |
| `bestWidths` | Unique short sides attaining `minArea`, capped at `maxSolutionSlots = 64` |

Every integer division stays exact because `shortSide` divides `minArea` by construction.

The table traces both optimal layouts for the sample input `(1, 2), (2, 3), (3, 4), (4, 5)`.

| Result | Layout | Oriented tiles | Box |
| --- | --- | --- | --- |
| `4 10` | Flanked stack | `(3, 4), (2, 1), (2, 3), (5, 4)` | `10 x 4` |
| `5 8` | Two-over-one+side | `(1, 2), (3, 2), (4, 3), (4, 5)` | `8 x 5` |

Both boxes reach area `40`, and sorting by `p` prints `4 10` before `5 8`.

## Code

The scanner skips non-digit bytes and reads positive integers in one pass over `inputData`.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsedValue
```

This loop handles extra spaces, tabs, blank lines, CRLF endings, and leading zeros in `O(bytes)` time.

The recorder normalizes each candidate box, resets on a smaller area, and deduplicates equal-area short sides.

```nim
proc recordBox(boxWidth: int, boxHeight: int, minArea: var int,
               bestWidths: var array[maxSolutionSlots, int], bestCount: var int) =
  var shortSide = boxWidth
  var longSide = boxHeight
  if shortSide > longSide:
    swap(shortSide, longSide)
  let boxArea = shortSide * longSide
  if boxArea < minArea:
    minArea = boxArea
    bestWidths[0] = shortSide
    bestCount = 1
  elif boxArea == minArea:
    var seen = false
    for idx in 0 ..< bestCount:
      if bestWidths[idx] == shortSide:
        seen = true
        break
    if not seen:
      bestWidths[bestCount] = shortSide
      inc bestCount
```

The fixed `array[maxSolutionSlots, int]` avoids heap allocation because no area up to `10000` has more than 32 divisor pairs.

The inner loop applies each orientation mask and tests the four guillotine templates plus the four-corner pinwheel check.

```nim
      recordBox(w0 + w1 + w2 + w3, max(max(h0, h1), max(h2, h3)),
                minArea, bestWidths, bestCount)
      recordBox(max(w0 + w1 + w2, w3), max(max(h0, h1), h2) + h3,
                minArea, bestWidths, bestCount)
      recordBox(max(w0 + w1, w2) + w3, max(max(h0, h1) + h2, h3),
                minArea, bestWidths, bestCount)
      recordBox(w0 + max(w1, w2) + w3, max(max(h0, h1 + h2), h3),
                minArea, bestWidths, bestCount)

      let cornerHeight = max(h0 + h2, h1 + h3)
      var cornerWidth = max(w0 + w1, w2 + w3)
      if h0 + h3 > cornerHeight and w0 + w3 > cornerWidth:
        cornerWidth = w0 + w3
      if h1 + h2 > cornerHeight and w1 + w2 > cornerWidth:
        cornerWidth = w1 + w2
      recordBox(cornerWidth, cornerHeight, minArea, bestWidths, bestCount)
```

The diagonal guards widen `cornerWidth` only when opposite corner tiles overlap vertically, catching non-guillotine pinwheels in `O(1)` time.

Insertion sort orders the winning short sides before the buffered writer flushes them to standard output.

```nim
  sortWidths(bestWidths, bestCount)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add $minArea
  outputBuffer.add '\n'
  for idx in 0 ..< bestCount:
    let shortSide = bestWidths[idx]
    let longSide = minArea div shortSide
    outputBuffer.add $shortSide
    outputBuffer.add ' '
    outputBuffer.add $longSide
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushBuffer(outputBuffer)
  flushBuffer(outputBuffer)
```

The final `flushBuffer` call writes the remaining block once after the loop ends.

## Complexity

The table reports time and space for each phase with `n = 4` rectangles and `k` optimal output pairs.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Enumerate permutations and rotations | `O(n! * 2^n)` = `O(1)` | `O(1)` |
| Deduplicate and sort optimal boxes | `O(k^2)` (`k <= 32`) | `O(1)` |
| Write output | `O(k)` | `O(flushBlockBytes)` |
| Total | `O(1)` (`1920` checks) | `O(1)` |

A naive grid search checks thousands of placement coordinates per trial box, while five closed-form checks finish in constant time.
