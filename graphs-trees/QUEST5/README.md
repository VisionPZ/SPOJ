# QUEST5 — Nail Them (SPOJ)

<https://www.spoj.com/problems/QUEST5/>

## Problem

Each table holds overlapping planks, each described by the interval it covers. Find the fewest nails that touch every plank, where one nail can fasten several planks at a shared point.

Input starts with the table count `t`. Each table gives `n`, then `n` lines `a b` with `0 <= a <= b <= 10000010`. Output one integer per table: the minimum nail count.

| Item | Bound |
|---|---|
| Tables `t` | at most 20 |
| Planks `n` per table | at most 10010 |
| Plank endpoints `a`, `b` | 0 to 10000010 |
| Judge limit | 1 s, 1536 MB |

The small bound on tables keeps the scan cheap; the plank count drives sorting cost.

The sample input:

```
2

3

1 5

3 5

2 4

2

1 4

4 5

```

The sample output:

```
1
1
```

## Idea

Take the plank that ends soonest, and nail it at its right end. That nail also fastens every other uncovered plank reaching that point. Repeat until no plank is left.

Think of a row of deadlines: you satisfy the closest deadline now, and that action often clears several tasks at once.

The algorithm sorts intervals by right end, then scans them once. Sorting costs `O(n log n)` per table; the scan costs `O(n)`. Trying every point or every subset of planks is far slower.

Greedy choice plus one linear scan gives the minimum count.

## Why It Works

1. After sorting, the first uncovered plank has the smallest right end among uncovered planks.
2. Every valid solution needs a nail inside that plank. Moving that nail to its right end keeps every later plank it covered, because later right ends are at least as large.
3. The exchange leaves the nail count unchanged, so an optimal solution exists with a nail at that right end.
4. Removing the covered planks leaves the same problem, so repeating the choice stays optimal.

The terms used by the scan:

| Term | Meaning |
|---|---|
| `intervals` | planks sorted by `rightEnd`, then by `leftEnd` |
| `lastNail` | position of the nail placed most recently |
| `leftEnd > lastNail` | test that the current plank misses every nail so far |
| `nailCount` | number of nails placed |

The table gives a direct reading of each branch in the scan.

A script-generated trace of the first sample table:

```
sorted: [2, 4], [1, 5], [3, 5]
[2, 4] leftEnd 2 > lastNail -1  -> nail at 4, count 1
[1, 5] leftEnd 1 <= lastNail 4  -> already fastened
[3, 5] leftEnd 3 <= lastNail 4  -> already fastened
answer 1
```

The trace ends with one nail at 4, which lies inside all three planks.

## Code

`firstDigitValue` turns a digit byte into a number. `flushBlockBytes` bounds each output write.

```nim
import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

The scanner walks one input buffer and builds integers without allocating tokens.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

The comparator orders planks by right end, then by left end.

```nim
proc compareIntervals(left: tuple[leftEnd: int, rightEnd: int], right: tuple[leftEnd: int, rightEnd: int]): int =
  if left.rightEnd < right.rightEnd: return -1
  if left.rightEnd > right.rightEnd: return 1
  if left.leftEnd < right.leftEnd: return -1
  if left.leftEnd > right.leftEnd: return 1
  return 0
```

**Driver.** Read every line once, sort, and place nails in one pass.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let tableCount = nextInt(inputData, scanPos)
var outputBuffer = ""

for tableIndex in 0..<tableCount:
  let plankCount = nextInt(inputData, scanPos)
  var intervals = newSeq[tuple[leftEnd: int, rightEnd: int]](plankCount)
  for plankIndex in 0..<plankCount:
    intervals[plankIndex].leftEnd = nextInt(inputData, scanPos)
    intervals[plankIndex].rightEnd = nextInt(inputData, scanPos)
  sort(intervals, compareIntervals)
  var nailCount = 0
  var lastNail = -1
  for plankIndex in 0..<plankCount:
    if intervals[plankIndex].leftEnd > lastNail:
      nailCount += 1
      lastNail = intervals[plankIndex].rightEnd
  outputBuffer.add $nailCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
```

`lastNail` starts at -1 because endpoints are never negative. One `sort` call sets up the linear pass, and `outputBuffer` flushes in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Sort | `O(n log n)` per table | `n` intervals |
| Nail placement | `O(n)` per table | constant |
| Output | one write per block | block buffer |

The sort dominates each table; the scan is linear.

| Measure | Big O |
|---|---|
| Time | `O(t * n log n)` |
| Space | `O(n)` |

A brute-force search over subsets of candidate points grows exponentially, while this greedy scan grows almost linearly.
