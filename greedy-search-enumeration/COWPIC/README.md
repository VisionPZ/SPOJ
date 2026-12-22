# COWPIC — Cow Photographs (SPOJ)

<https://www.spoj.com/problems/COWPIC/>

## Problem

Farmer John lines up N cows numbered 1..N. He accepts a line-up only when cow i stands to the left of cow i+1 for every i, and cow N stands to the left of cow 1, except that the leftmost cow is excused because no cow can stand left of it. In plain terms, the accepted line-ups are the N cyclic rotations of `1 2 ... N`. An adjacent swap of two cows costs one minute; find the minimum minutes to reach any accepted line-up.

Input: one integer N, then N lines each holding one cow number (a permutation of 1..N). Output: one integer, the minimum number of adjacent swaps.

| Item | Bound |
|---|---|
| Cows N | 1 to 100000 |
| Cow numbers | a permutation of 1..N |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Sample input:

```
5
3
5
4
2
1
```

Sample output:

```
2
```

## Idea

Sorting to `1 2 ... N` is not always best, because the accepted line may start at any cow. The aha: picture the numbers on a ring and allow any cut. It is like a ring of names: you may cut the ring anywhere before reading it, and you want the cut that needs the fewest crossings to line up.

Count inversions once against `1..N` with a Fenwick tree (a binary indexed tree that answers prefix counts in `O(log N)`). Then slide the cut: moving cow k from the front of the target to the back flips its order against every other cow, so the swap count changes by `N - 1 - 2 * p`, where p is cow k's 0-indexed position in the line. Track the smallest value over the N cuts.

Each cow costs `O(log N)` in the Fenwick pass and each rotation costs `O(1)`. Recomputing inversions for every rotation instead costs `O(N^2 log N)`, which is hopeless at N = 100000.

The takeaway: one inversion count plus N cheap updates replaces N full recounts.

## Why It Works

1. Adjacent swaps and inversions move together: one swap changes the inversion count of the line against a fixed target by exactly one, and bubble sort reaches the target in exactly that many swaps. So the minimum swaps to a target equals its inversion count.
2. An accepted line-up is a cyclic rotation of `1 2 ... N`. The cow at the line's left end has no cow to its left, so the wrap pair is excused there.
3. When the target rotates from starting at k to starting at k+1, only cow k changes relative order: it was before every cow, and now it is after every cow.
4. If cow k sits at 0-indexed position p, then p cows are before it. The flip removes p inversions and adds N-1-p, a change of `N - 1 - 2p`.
5. Starting from the `1..N` count, applying fact 4 for k = 1..N-1 visits every rotation, and the minimum is the answer.

| Term | Meaning |
|---|---|
| `inversions` | swap count for the current rotation |
| `cowPosition[cow]` | 0-indexed place of that cow in the line |
| `cowCount - 1 - 2 * cowPosition[cow]` | change when that cow moves from target front to target back |
| `bestInversions` | smallest count seen over all rotations |

The table names each quantity in the sweep.

A script trace on the sample shows the cut moving:

| Target rotation | Change | Inversions |
|---|---|---|
| 1 2 3 4 5 | start | 8 |
| 2 3 4 5 1 | -4 | 4 |
| 3 4 5 1 2 | -2 | 2 |
| 4 5 1 2 3 | +4 | 6 |
| 5 1 2 3 4 | +0 | 6 |

The minimum is 2, reached by the accepted line 3 4 5 1 2, matching the sample.

## Code

**Bulk input.** Read the whole stream once into one buffer.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
```

The loop keeps every byte, and the scanner below walks the buffer by index. One read pass costs `O(input bytes)`.

**Integer scanner.** Skip separators, then read digits.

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

Any whitespace works as a separator, so spaces, tabs, CRLF and blank lines all parse. Each digit is visited once.

**Load the line.** Record each cow and its position.

```nim
let cowCount = nextInt(inputData, scanPos)

var cowOrder: seq[int] = newSeq[int](cowCount)
var cowPosition: seq[int] = newSeq[int](cowCount + 1)
for lineIndex in 0..<cowCount:
  let cow = nextInt(inputData, scanPos)
  cowOrder[lineIndex] = cow
  cowPosition[cow] = lineIndex
```

`cowPosition` is what makes each later rotation update `O(1)`. It costs one array of N+1 integers.

**Fenwick tree.** Prefix counts over cow numbers.

```nim
proc addCow(at: int) =
  var index = at
  while index <= cowCount:
    fenwick[index] += 1
    index += index and (-index)

proc countAtMost(at: int): int =
  var index = at
  var total = 0
  while index > 0:
    total += fenwick[index]
    index -= index and (-index)
  return total
```

`index and (-index)` isolates the lowest set bit, so each operation touches `O(log N)` cells. No hash container is involved.

**First inversion count.** Cows seen so far that are larger than the current one.

```nim
var inversions = 0'i64
for seen in 0..<cowCount:
  let cow = cowOrder[seen]
  inversions += int64(seen - countAtMost(cow))
  addCow(cow)
```

`seen - countAtMost(cow)` counts earlier cows above this one. The count is a 64-bit integer because N = 100000 allows about 5 billion inversions.

**Rotation sweep.** Move each cow from the target front to the target back.

```nim
var bestInversions = inversions
for cow in 1..<cowCount:
  inversions += int64(cowCount - 1 - 2 * cowPosition[cow])
  if inversions < bestInversions:
    bestInversions = inversions
```

After N-1 updates every rotation has been priced, and the loop keeps the minimum.

**Output.** One integer and a newline.

```nim
var outputBuffer = ""
outputBuffer.add $bestInversions
outputBuffer.add '\n'
stdout.write outputBuffer
```

The whole output is a few bytes, so one write is enough.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan | `O(input bytes)` | `O(input bytes)` |
| Fenwick inversion pass | `O(N log N)` | `O(N)` |
| Rotation sweep | `O(N)` | `O(1)` extra |
| Output | `O(1)` | `O(1)` |

| Measure | Big O |
|---|---|
| Time | `O(N log N)` |
| Space | `O(N)` |

The naive route tries every rotation and recounts inversions, `O(N^2 log N)` time, so the single count plus sweep is what makes N = 100000 fast.
