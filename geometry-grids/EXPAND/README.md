# EXPAND — Barn Expansion (SPOJ)

<https://www.spoj.com/problems/EXPAND/>

## Problem

Axis-aligned barns stand on a farm without overlapping, though their walls and corners may meet. Count the barns with room to expand: a barn has room only when no other barn shares any part of its boundary, and a shared corner blocks both barns.

Input: `t`, the number of test cases. Each test case starts with `n`, then `n` lines `A B C D` giving the lower-left and upper-right corners of one barn. Output: for each test case, one line with the number of barns that can expand.

| Item | Bound |
|---|---|
| Test cases t | first line of the input |
| Barns n per case | 1 ≤ n ≤ 25,000 |
| Coordinates | 0 .. 1,000,000 |
| Judge limit | 2000 ms, 1536 MB |

Barns do not overlap, but may share sides or corners.

```
1
5
0 2 2 7
3 5 5 8
4 2 6 4
6 1 8 6
0 0 8 1
```

```
2
```

## Idea

Slide a ruler along the x-axis and watch where barn walls line up. Two barns can touch only when one of their vertical walls sits on the same x as one of the other's, and their y-ranges meet; the same holds for horizontal walls on a shared y.

The program reads `t` first, then solves every test case with the same two sweeps. For one case it builds two vertical edges per barn, sorts them by x and then by the start of the y-range, and walks each equal-x group once. It keeps the highest y-end seen in the group: any range that starts at or below that end meets the barn owning it, so both barns are marked. A range that starts above the highest end meets nothing earlier and becomes the new highest. A second sweep repeats the idea for horizontal edges.

Sorting costs O(n log n) per case and each sweep costs O(n), so one case is O(n log n). Checking every pair instead costs O(n²) per case, about 312 million tests at n = 25,000.

## Why It Works

1. A barn can expand exactly when no other barn's boundary meets it, and the statement rules out interior overlap. So two barns are blocked precisely when their closed rectangles intersect.
2. Two closed rectangles intersect when their x-ranges overlap and their y-ranges overlap. It is enough to test these two axes separately.
3. Each barn has vertical edges at x1 and x2 and horizontal edges at y1 and y2. A wall contact or a corner contact puts two edges on the same x or the same y with overlapping perpendicular ranges.
4. Within one x, sorting the y-ranges by start turns the group into one linear scan. The highest end so far belongs to an earlier barn; a new range that starts at or below it meets that barn, because both ranges contain the point where the new range starts. A range above that end meets no earlier range.
5. The y pass repeats the scan with x-ranges. Every shared wall and every shared corner is caught by one of the two passes.

| Term | Meaning |
|---|---|
| `Edge` | One wall of one barn: a fixed coordinate plus the perpendicular range |
| `edgeList` | All 2n edges of one axis, sorted by coordinate then range start |
| `highestEnd` | Largest perpendicular end seen so far in the current equal-coordinate group |
| `canExpand` | Starts true for every barn and turns false when a contact is found |

The sample shows the sweep in numbers. Only the first two barns never share a coordinate with a meeting range.

| Barn | x-edges | y-edges | Contact | Partner |
|---|---|---|---|---|
| 1 | 0, 2 | 2, 7 | none | none |
| 2 | 3, 5 | 5, 8 | none | none |
| 3 | 4, 6 | 2, 4 | x = 6, y-ranges [2,4] and [1,6] meet | 4 |
| 4 | 6, 8 | 1, 6 | x = 6 and y = 1 | 3, 5 |
| 5 | 0, 8 | 0, 1 | y = 1, x-ranges [6,8] and [0,8] meet | 4 |

Barns 1 and 2 stay unmarked, so the answer is 2. A contact anywhere is enough to block a barn, which is why one mark per pair is all the sweep keeps.

## Code

**Setup and scanner.** The input is read once into one buffer and parsed by index.

```nim
{.passC: "-O3".}
{.push checks: off.}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, position: var int): int =
  while position < data.len and (data[position] < '0' or data[position] > '9'):
    position += 1
  var value = 0
  while position < data.len and data[position] >= '0' and data[position] <= '9':
    value = value * 10 + int(data[position]) - firstDigitValue
    position += 1
  return value
```

The scan skips every non-digit, so spaces, tabs, blank lines and `\r` cost nothing. `scanPos` walks the whole stream from the first line to the last.

**Output helper.** Answers collect in one buffer and leave in 256 KiB blocks.

```nim
var outputBuffer = ""

proc ensureFlush() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc writeInt(value: int) =
  if value == 0:
    outputBuffer.add '0'
    ensureFlush()
    return
  var number = value
  var digits: array[10, char]
  var digitCount = 0
  while number > 0:
    digits[digitCount] = char(firstDigitValue + number mod 10)
    number = number div 10
    digitCount += 1
  for index in countdown(digitCount - 1, 0):
    outputBuffer.add digits[index]
  ensureFlush()
```

`writeInt` formats one count without a temporary string. One `'\n'` follows each count, and the final write pushes the last partial block.

**Types, data, and markers.** One edge record and the shared arrays reused by every test case.

```nim
import algorithm

type Rectangle = object
  x1: int
  y1: int
  x2: int
  y2: int

type Edge = object
  coordinate: int
  lo: int
  hi: int
  rectIndex: int

proc edgeCompare(left, right: Edge): int =
  if left.coordinate < right.coordinate: return -1
  if left.coordinate > right.coordinate: return 1
  if left.lo < right.lo: return -1
  if left.lo > right.lo: return 1
  if left.hi < right.hi: return -1
  if left.hi > right.hi: return 1
  return 0

var rectCount = 0
var rects: seq[Rectangle] = @[]
var canExpand: seq[bool] = @[]
var edgeList: seq[Edge] = @[]
```

`edgeCompare` orders by fixed coordinate, then by range start. A tie on the start falls back to the end, which keeps the scan deterministic.

**Axis sweep.** One proc serves both axes: `useXAxis` picks vertical walls with y-ranges or horizontal walls with x-ranges.

```nim
proc markAxisTouches(useXAxis: bool) =
  edgeList.setLen(rectCount * 2)
  for i in 0..<rectCount:
    if useXAxis:
      edgeList[i * 2] = Edge(coordinate: rects[i].x1, lo: rects[i].y1,
                             hi: rects[i].y2, rectIndex: i)
      edgeList[i * 2 + 1] = Edge(coordinate: rects[i].x2, lo: rects[i].y1,
                                 hi: rects[i].y2, rectIndex: i)
    else:
      edgeList[i * 2] = Edge(coordinate: rects[i].y1, lo: rects[i].x1,
                             hi: rects[i].x2, rectIndex: i)
      edgeList[i * 2 + 1] = Edge(coordinate: rects[i].y2, lo: rects[i].x1,
                                 hi: rects[i].x2, rectIndex: i)
  edgeList.sort(edgeCompare)
  var index = 0
  while index < edgeList.len:
    let coordinate = edgeList[index].coordinate
    var highestEnd = -1
    var highestIndex = -1
    while index < edgeList.len and edgeList[index].coordinate == coordinate:
      let edge = edgeList[index]
      if highestIndex >= 0 and edge.lo <= highestEnd:
        canExpand[edge.rectIndex] = false
        canExpand[highestIndex] = false
      if edge.hi > highestEnd:
        highestEnd = edge.hi
        highestIndex = edge.rectIndex
      index += 1
```

The outer loop walks one equal-coordinate group at a time. Inside a group the ranges arrive sorted by start, so one pass with `highestEnd` finds every overlap. The two `canExpand` writes block both barns of a contact.

**Count and output.** Each case resets its own rectangle count and marker array, then both sweeps run.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  rectCount = nextInt(inputData, scanPos)
  rects.setLen(rectCount)
  canExpand.setLen(rectCount)
  for i in 0..<rectCount:
    let x1 = nextInt(inputData, scanPos)
    let y1 = nextInt(inputData, scanPos)
    let x2 = nextInt(inputData, scanPos)
    let y2 = nextInt(inputData, scanPos)
    rects[i] = Rectangle(x1: x1, y1: y1, x2: x2, y2: y2)
    canExpand[i] = true
  markAxisTouches(true)
  markAxisTouches(false)
  var expandCount = 0
  for i in 0..<rectCount:
    if canExpand[i]:
      expandCount += 1
  writeInt(expandCount)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

`canExpand[i] = true` runs for every barn of every case, so a previous case can never leave a stale mark. The final pass counts the barns that survived both sweeps.

## Complexity

Each barn adds two edges per axis. Sorting dominates, and each equal-coordinate group is scanned once.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | input buffer |
| Build edges | O(n) per case | O(n) |
| Sort edges | O(n log n) per case | O(n) |
| Sweep groups | O(n) per case | O(1) extra |
| Count | O(n) per case | O(1) |
| Total | O(input bytes + Σ n log n) | O(max n) |

| Measure | Big O |
|---|---|
| Time per case | O(n log n) |
| Space | O(n) |

The naive pair check is O(n²) per case and reaches 312 million tests at the maximum n. Takeaway: sort the edges by coordinate, then let one linear scan per coordinate mark the touching barns.
