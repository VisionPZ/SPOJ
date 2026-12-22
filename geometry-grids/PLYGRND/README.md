# PLYGRND — Playground (SPOJ)

<https://www.spoj.com/problems/PLYGRND/>

## Problem

Given up to 20 half-circle wires with radii a1..aK, decide whether some can close a shape. The shape must be one connected loop that never crosses itself.

Each data set gives K on its own line, then the K radii. A line holding 0 ends the input.

Output one line per data set: `YES` when a closed shape exists, `NO` otherwise.

| Item | Bound |
|---|---|
| Wires per data set | 1 to 20 |
| Radius | 0 < ai < 10^7, at most 3 decimals |
| Data sets | until a 0 line |
| Judge limit | 1 s, 1536 MB, 50000 B source |

K is at most 20, so checking subsets is cheap; exact arithmetic is the real concern.

The sample input:

```
1
4.000
2
1.000 1.000
3
1.455 2.958 4.424
7
1.230 2.577 3.411 2.968 5.301 4.398 6.777
0
```

The sample output:

```
NO
YES
NO
YES
```

## Idea

Think of laying sticks end to end. A loop closes when no single stick is longer than all the others combined. Half-circle wires obey the same rule, because the two ends of a wire are exactly its diameter apart.

The algorithm sorts each data set ascending and scans prefix sums. A wire can be the longest of a working subset when the smaller wires together are at least as long. That check costs `O(K)` after an `O(K^2)` insertion sort, and K is at most 20.

Trying every subset instead costs `O(2^K * K)`, which is over a million subsets at K = 20. The prefix scan reaches the same answer because extra small wires only add length.

Takeaway: a closed loop exists exactly when the wires are not superincreasing.

## Why It Works

1. Replace every half-circle by its diameter, the segment between its two ends. A closed shape of arcs gives a closed polygon of these segments.
2. A set of segments closes into a polygon exactly when the longest is at most the sum of the rest. That is the polygon inequality, and equality is allowed.
3. The converse holds for arcs: build a convex polygon from the diameters, then bulge each half-circle outward. The result is simple and closed.
4. When the longest equals the sum of the rest, put the longest arc on one side and all others on the other side. They tile the same diameter and meet only at its ends.
5. So a chosen subset works exactly when its longest wire is at most the sum of the others.
6. Sorted ascending, if some wire is at most the sum of all smaller ones, the prefix up to it works. If every wire is larger than the sum of smaller ones, every subset inherits that and none works.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `nextScaled` | reads one number as thousandths |
| `scaleFactor` | 1000, turns a radius into thousandths |
| `wireLengths` | radii of one data set, in thousandths |
| `smallerSum` | total length of wires before the current one |
| `canClose` | true when some wire is covered by smaller ones |

Every length is an integer count of thousandths, so no rounding error can flip a comparison.

A script trace for three small cases:

```
wires ['1.000', '2.000', '3.000'] -> sorted ['1.000', '2.000', '3.000']
  1.000 <= 0.000? start, sum 0.000 -> 1.000
  2.000 <= 1.000? no, sum 1.000 -> 3.000
  3.000 <= 3.000? yes -> YES

wires ['1.000', '2.000', '4.000'] -> sorted ['1.000', '2.000', '4.000']
  1.000 <= 0.000? start, sum 0.000 -> 1.000
  2.000 <= 1.000? no, sum 1.000 -> 3.000
  4.000 <= 3.000? no, sum 3.000 -> 7.000
  no wire is covered by the rest -> NO

wires ['10.000', '3.000', '3.000', '3.000'] -> sorted ['3.000', '3.000', '3.000', '10.000']
  3.000 <= 0.000? start, sum 0.000 -> 3.000
  3.000 <= 3.000? yes -> YES
```

The last case shows that using every wire is not required. The 10.000 wire is too long, but two 3.000 wires already close.

## Code

**Decimal scanner.** It reads a number exactly, as thousandths.

```nim
  var fraction: int64 = 0
  if pos < data.len and data[pos] == '.':
    inc pos
    var place: int64 = 100
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if place > 0:
        fraction = fraction + int64(ord(data[pos]) - firstDigitValue) * place
        place = place div 10
      inc pos
  result = whole * scaleFactor + fraction
```

`place` starts at 100 and drops by a factor of ten, so `1.5` becomes 1500, not 15. Digits past the third after the point are consumed and dropped.

**Insertion sort.** At most 20 wires, so a simple sort beats any setup cost.

```nim
  for outer in 1 .. wireCount - 1:
    let current = wireLengths[outer]
    var inner = outer - 1
    while inner >= 0 and wireLengths[inner] > current:
      wireLengths[inner + 1] = wireLengths[inner]
      dec inner
    wireLengths[inner + 1] = current
```

Each wire moves left past longer ones once, so the sort is `O(K^2)` and needs no extra array.

**Prefix check.** One wire must be covered by all smaller ones.

```nim
  var smallerSum: int64 = 0
  for index in 0 .. wireCount - 1:
    if index > 0 and smallerSum >= wireLengths[index]:
      return true
    smallerSum = smallerSum + wireLengths[index]
  return false
```

The `index > 0` guard keeps a single wire from closing against an empty sum. `>=` allows the equality case, where the wires still form a shape.

**Main loop.** Read K, read K radii, answer, repeat until the 0 line.

```nim
while true:
  let wireCount = int(nextScaled(inputData, scanPos) div scaleFactor)
  if wireCount <= 0:
    break
  wireLengths.setLen 0
  for _ in 0 .. wireCount - 1:
    wireLengths.add nextScaled(inputData, scanPos)
```

`nextScaled` skips any separator, so spaces, tabs, CRLF and blank lines all parse the same way. K is read through the same scanner and divided by 1000.

**Output.** Answers collect in one buffer and flush in blocks.

```nim
  if canClose(wireLengths):
    outputBuffer.add "YES\n"
  else:
    outputBuffer.add "NO\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Each answer is four bytes or fewer, and the buffer flushes only after 256 KiB, so the number of writes stays small.

## Complexity

The input dominates: one read, one short sort and scan per data set, one buffered write.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Sort per set | `O(K^2)` | `O(K)` |
| Prefix scan per set | `O(K)` | `O(K)` |
| Output | `O(answers)` | `O(block buffer)` |

With K at most 20 the per-set work is tiny, and the whole run is linear in the input.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input bytes + data sets * K^2)` |
| Space | `O(input bytes)` |

The naive subset search would be `O(data sets * 2^K * K)`. That grows exponentially in K instead of linearly in the input.
