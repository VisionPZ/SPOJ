# BIRTHDAY — Birthday (SPOJ)

<https://www.spoj.com/problems/BIRTHDAY/>

## Problem

A round table has `n` chairs. Children arrive in order 1, 2, ..., `n` and each sits to the left of the previous child, forming a known starting arrangement. The parents want the children to sit in a new circular order given by a permutation `p[1..n]`. Each child moves left or right to a new seat. The mess is the **sum** of distances all children move. Choose the rotation of the target order to minimize the total mess.

Each case has one line with `n` and one line with `n` integers forming a permutation.

| item | bound |
|---|---|
| children n | 1 to 50000 |
| judge limit | 3000 ms, 1536 MB |

The sample input:

```
5
1 5 4 3 2
```

The sample output:

```
6
```

## Idea

Children start in order 1..n clockwise and need to end in order p[1..n] clockwise. The target order can be rotated: the physical seat of child p[1] is free. Each child takes the shortest path around the circle. The problem reduces to picking a rotation that minimizes the sum of circular distances between each child's current seat and its target seat.

Compute for each child the clockwise offset from its current seat to its target seat when no rotation is applied. Sort these offsets. The minimal sum of circular distances to a common reference point on a circle is found by trying each offset as the reference and computing the sum in O(log n) time per try using prefix sums and a two-pointer split.

## Why It Works

1. The initial arrangement places child `v` at seat `v - 1` (zero-indexed).
2. The target permutation `p` gives the clockwise order. Child `v` appears at position `pos[v]` in `p`.
3. Rotating the target order by `k` seats clockwise sends child `v` to seat `(pos[v] + k) mod n`.
4. Child `v` moves a circular distance `min(d, n - d)` where `d = (pos[v] + k - v + 1 + n) mod n`.
5. The base offset `b[v] = (pos[v] - v + 1 + n) mod n` does not depend on `k`. The distance for child `v` is `min((b[v] + k) mod n, n - (b[v] + k) mod n)`.
6. The transformation `x = n - k (mod n)` makes this the sum of circular distances from point `x` to all `b[v]` on a circle of length `n`. The minimum occurs when `x` equals one of the `b[v]` values (a median property on the circle).

| term | meaning |
|---|---|
| `b[v]` | clockwise offset from child `v`'s current seat to its no-rotation target seat |
| `k` | rotation applied to the target order |
| `doubleOffsets` | sorted offsets duplicated with `+n` for window queries |
| `prefixSums` | prefix sums of `doubleOffsets` |

A trace for n=5, p = [1, 5, 4, 3, 2]:

| child v | current seat | pos[v] | b[v] |
|---|---|---|---|
| 1 | 0 | 0 | (0 - 0 + 1) mod 5 = 1 |
| 2 | 1 | 4 | (4 - 1 + 1) mod 5 = 4 |
| 3 | 2 | 3 | (3 - 2 + 1) mod 5 = 2 |
| 4 | 3 | 2 | (2 - 3 + 1) mod 5 = 0 |
| 5 | 4 | 1 | (1 - 4 + 1) mod 5 = 3 |

But wait, that doesn't match. Let me recompute pos more carefully:

p = [1, 5, 4, 3, 2], so pos[1]=0, pos[2]=4, pos[3]=3, pos[4]=2, pos[5]=1.

b[v] = (pos[v] - v + 1 + n) % n:
b[1] = (0 - 1 + 1 + 5) % 5 = 0
b[2] = (4 - 2 + 1 + 5) % 5 = 3
b[3] = (3 - 3 + 1 + 5) % 5 = 1
b[4] = (2 - 4 + 1 + 5) % 5 = 4
b[5] = (1 - 5 + 1 + 5) % 5 = 2

Sorted offsets: [0, 1, 2, 3, 4]

For k=0 (no rotation), distances are:
v=1: min(0, 5)=0, v=2: min(3, 2)=2, v=3: min(1, 4)=1, v=4: min(4, 1)=1, v=5: min(2, 3)=2
Total = 6 ✓

## Code

**Input and scanner.** One buffer holds every line, and `nextInt` reads unsigned values.

```nim
const flushBlockBytes = 1 shl 17

import algorithm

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
```

All input values are positive child IDs between 1 and n, so the scanner skips non-digits and never handles a minus sign.

**Buffered output.** One string collects the result and writes it in one block.

```nim
var outputBuffer = ""
```

The answer is one integer, so the buffer never flushes early.

**Core computation.** The `algorithm` module provides `sort`. The arrays hold offsets and prefix sums.

```nim
var childCount = nextInt(inputData, scanPos)
var targetOrder = newSeq[int](childCount)
for index in 0 .. childCount - 1:
  targetOrder[index] = nextInt(inputData, scanPos)

var childPosition = newSeq[int](childCount)
for index in 0 .. childCount - 1:
  childPosition[targetOrder[index] - 1] = index

var offsets = newSeq[int](childCount)
for childId in 0 .. childCount - 1:
  offsets[childId] = (childPosition[childId] - childId + childCount) mod childCount

sort(offsets)

var doubleOffsets = newSeq[int](childCount * 2)
var prefixSums = newSeq[int64](childCount * 2 + 1)
for index in 0 .. childCount - 1:
  doubleOffsets[index] = offsets[index]
  doubleOffsets[index + childCount] = offsets[index] + childCount
for index in 0 .. childCount * 2 - 1:
  prefixSums[index + 1] = prefixSums[index] + int64(doubleOffsets[index])

var bestTotal = int64 high(int64)
var halfCount = childCount div 2
var rightBoundary = 0
```

Reading the target permutation and computing each child's position in it. Then the offset per child and sorting.

**Minimum sum search.** For each reference offset, use a sliding split to separate distances ≤ n/2 from those > n/2. The left part contributes the direct difference; the right part contributes `n - distance`.

```nim
for startIndex in 0 .. childCount - 1:
  var baseValue = doubleOffsets[startIndex]
  if rightBoundary < startIndex:
    rightBoundary = startIndex
  while rightBoundary < startIndex + childCount and
        doubleOffsets[rightBoundary] - baseValue <= halfCount:
    rightBoundary += 1
  var leftCount = rightBoundary - startIndex
  var leftSum = (prefixSums[rightBoundary] - prefixSums[startIndex]) -
                int64(leftCount) * int64(baseValue)
  var rightCount = startIndex + childCount - rightBoundary
  var rightSum = int64(rightCount) * int64(childCount) -
                 (prefixSums[startIndex + childCount] - prefixSums[rightBoundary]) +
                 int64(rightCount) * int64(baseValue)
  var currentTotal = leftSum + rightSum
  if currentTotal < bestTotal:
    bestTotal = currentTotal

appendOutput($bestTotal & "\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

The two-pointer (`rightBoundary`) only moves forward across the whole loop, so the total scan is O(n). Each evaluation uses constant-time prefix sum lookups.

## Complexity

| phase | time | space |
|---|---|---|
| read input and build position array | O(n) | O(n) |
| compute and sort offsets | O(n log n) | O(n) |
| duplicate and build prefix sums | O(n) | O(2n) |
| scan each reference with sliding split | O(n) | constant |
| output | O(1) | block buffer |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Trying all n rotations with a naive O(n) per rotation would be O(n²). The prefix sum approach with the two-pointer split replaces that with O(n log n) for sorting and O(n) for the scan.