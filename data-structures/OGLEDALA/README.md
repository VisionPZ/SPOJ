# OGLEDALA — Ogledala (SPOJ)

<https://www.spoj.com/problems/OGLEDALA/>

## Problem

Ladies arrive one by one into a row of washbasins and each takes the middle of the longest free run, choosing the leftmost run on a tie. Some basins are occupied before arrivals start. Given the labels of selected ladies, report the basin each one takes, including ladies who were already present.

Input gives M, N, and Q, then the N increasing occupied labels, then the Q increasing lady labels. Output Q lines, one basin label per requested lady.

| item | bound |
|---|---|
| basins M | up to 100000000000000 |
| initial ladies N | 1 to 100000 |
| queries Q | 1 to 100000 |
| judge limit | 7000 ms, 1536 MB |

The large M rules out simulating every arrival up to a large label.

Sample input:

```
7 1 4 4 2 3 4 5
```

Sample output:

```
2
6
1
3
```

## Idea

Picture each free run as a rope that gets cut in half whenever someone steps into its middle. Longer ropes are always used before shorter ones, like serving the longest queue first. All runs of the same length are served from left to right. Count how many gaps of each length ever appear, then jump straight to the bucket holding a requested arrival rank. Dynamic frequency propagation builds those counts, and a recursive descent finds one gap by rank. Scanning arrivals one by one would cost up to M steps, while this method costs roughly logarithmic work per query.

## Why It Works

1. Splitting a gap of length L creates children of length floor((L-1)/2) and ceil((L-1)/2).
2. Both children are shorter than L, so no new gap of length L appears after L gaps are done.
3. Therefore all gaps of length L are occupied before any shorter gap.
4. Within one length, the leftmost gap wins every tie, so gaps are served left to right.
5. Frequency propagation from a root length gives the count of every descendant length.
6. A rank in a bucket selects one gap, and its midpoint is the occupied basin.

| term | meaning |
|---|---|
| `initialGaps` | free runs left over from the initially occupied basins |
| `entries` | flat `(gapLength, gapCount, rootIndex)` records across all runs |
| `radixSortEntries` | stable 3-pass 16-bit radix sort by `gapLength` descending |
| `countGapsIn` | `O(log L)` level-by-level count of target-length descendants |
| `selectGap` | iterative descent locating the gap of a target length at a given rank |

The bucket table turns an arrival label into a direct lookup.

A script trace over the sample gaps gives these buckets and answers:

```
gap [1,3] length 3, gap [5,7] length 3
length 3: 2 gaps, arrivals 1 and 2, midpoints 2 and 6
length 1: 4 gaps, arrivals 3 to 6, midpoints 1, 3, 5, 7
lady 2 -> rank 1 -> 2
lady 3 -> rank 2 -> 6
lady 4 -> rank 3 -> 1
lady 5 -> rank 4 -> 3
```

The four answers match the sample output.

A lady whose label is at most N keeps her initial basin, so no arrival rank is needed.

## Code

**Types, I/O, and radix sort.** Flat entry records are sorted stably by `gapLength` descending, preserving `rootIndex` ascending order.

```nim
{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1
const maxKeyMask = (1'u64 shl 48) - 1'u64

type
  Gap = object
    leftEdge: int64
    gapLength: int64

  Entry = object
    gapLength: int64
    gapCount: int64
    rootIndex: int32

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var radixCounts: array[radixSize, int]

proc radixSortEntries(a: var seq[Entry]) =
  let n = a.len
  if n <= 1:
    return
  var tmp = newSeq[Entry](n)
  for pass in 0 .. 2:
    let shift = pass * radixBits
    for b in 0 ..< radixSize:
      radixCounts[b] = 0
    for i in 0 ..< n:
      let key = maxKeyMask - uint64(a[i].gapLength)
      let bucket = int((key shr shift) and uint64(radixMask))
      radixCounts[bucket] += 1
    var total = 0
    for b in 0 ..< radixSize:
      let c = radixCounts[b]
      radixCounts[b] = total
      total += c
    for i in 0 ..< n:
      let key = maxKeyMask - uint64(a[i].gapLength)
      let bucket = int((key shr shift) and uint64(radixMask))
      tmp[radixCounts[bucket]] = a[i]
      radixCounts[bucket] += 1
    swap(a, tmp)
```

All gap lengths are under `2^48`, so three 16-bit passes sort all entries in linear time.

**Level-by-level counting and gap selection.** At every split depth, a gap produces at most two consecutive lengths `lo` and `lo + 1`.

```nim
proc countGapsIn(gapLength: int64, targetLength: int64): int64 =
  if gapLength < targetLength:
    return 0
  if gapLength == targetLength:
    return 1
  var lo = gapLength
  var cLo: int64 = 1
  var cHi: int64 = 0
  while lo + 1 >= targetLength:
    if lo == 1 and targetLength == 1:
      return cLo + cHi
    if lo == targetLength:
      return cLo
    if lo + 1 == targetLength:
      return cHi
    if lo <= 1:
      break
    if (lo and 1) == 1:
      let k = lo shr 1
      let newCLo = cLo + cLo + cHi
      let newCHi = cHi
      lo = k
      cLo = newCLo
      cHi = newCHi
    else:
      let k = lo shr 1
      let newCLo = cLo
      let newCHi = cLo + cHi + cHi
      lo = k - 1
      cLo = newCLo
      cHi = newCHi
  return 0

proc selectGap(startLeft: int64, startLen: int64, targetLength: int64, startRank: int64): int64 =
  var leftEdge = startLeft
  var gapLength = startLen
  var remaining = startRank
  while true:
    if gapLength == targetLength:
      if remaining == 1:
        return leftEdge
      remaining -= 1
    let firstLength = (gapLength - 1) shr 1
    let secondLength = gapLength - 1 - firstLength
    let midpoint = leftEdge + firstLength
    let firstCount = countGapsIn(firstLength, targetLength)
    if remaining <= firstCount:
      gapLength = firstLength
    else:
      leftEdge = midpoint + 1
      gapLength = secondLength
      remaining -= firstCount
```

No hash table or recursion is needed: `countGapsIn` runs in `O(log L)` with four scalars.

**Sweep over sorted entries and queries.** Since `B` is strictly increasing, one linear pass answers all queries.

```nim
let washbasinCount = nextInt64(inputData, scanPos)
let initialLadyCount = int(nextInt64(inputData, scanPos))
let queryCount = int(nextInt64(inputData, scanPos))

var occupiedLabels = newSeq[int64](initialLadyCount + 1)
for ladyIndex in 1 .. initialLadyCount:
  occupiedLabels[ladyIndex] = nextInt64(inputData, scanPos)

var requestedLadies = newSeq[int64](queryCount)
for queryIndex in 0 ..< queryCount:
  requestedLadies[queryIndex] = nextInt64(inputData, scanPos)

var initialGaps = newSeqOfCap[Gap](initialLadyCount + 1)
if occupiedLabels[1] > 1:
  initialGaps.add Gap(leftEdge: 1, gapLength: occupiedLabels[1] - 1)
for ladyIndex in 1 ..< initialLadyCount:
  let gLen = occupiedLabels[ladyIndex + 1] - occupiedLabels[ladyIndex] - 1
  if gLen > 0:
    initialGaps.add Gap(leftEdge: occupiedLabels[ladyIndex] + 1, gapLength: gLen)
if occupiedLabels[initialLadyCount] < washbasinCount:
  initialGaps.add Gap(leftEdge: occupiedLabels[initialLadyCount] + 1,
                      gapLength: washbasinCount - occupiedLabels[initialLadyCount])

var entries = newSeqOfCap[Entry](initialGaps.len * 48)
for rootIdx in 0 ..< initialGaps.len:
  var lo = initialGaps[rootIdx].gapLength
  var cLo: int64 = 1
  var cHi: int64 = 0
  while true:
    if cHi > 0:
      entries.add Entry(gapLength: lo + 1, gapCount: cHi, rootIndex: int32(rootIdx))
    if lo == 1:
      if cLo + cHi > 0:
        entries.add Entry(gapLength: 1, gapCount: cLo + cHi, rootIndex: int32(rootIdx))
      break
    if lo > 0 and cLo > 0:
      entries.add Entry(gapLength: lo, gapCount: cLo, rootIndex: int32(rootIdx))
    if lo == 0:
      break
    if (lo and 1) == 1:
      let k = lo shr 1
      let newCLo = cLo + cLo + cHi
      let newCHi = cHi
      lo = k
      cLo = newCLo
      cHi = newCHi
    else:
      let k = lo shr 1
      let newCLo = cLo
      let newCHi = cLo + cHi + cHi
      lo = k - 1
      cLo = newCLo
      cHi = newCHi

radixSortEntries(entries)

var qi = 0
let n64 = int64(initialLadyCount)
while qi < queryCount and requestedLadies[qi] <= n64:
  appendOutput($occupiedLabels[int(requestedLadies[qi])])
  outputBuffer.add '\n'
  qi += 1

var runningTotal: int64 = 0
var ei = 0
while qi < queryCount and ei < entries.len:
  let e = entries[ei]
  let nextTotal = runningTotal + e.gapCount
  while qi < queryCount and requestedLadies[qi] - n64 <= nextTotal:
    let localRank = (requestedLadies[qi] - n64) - runningTotal
    let g = initialGaps[int(e.rootIndex)]
    let selectedLeft = selectGap(g.leftEdge, g.gapLength, e.gapLength, localRank)
    let ans = selectedLeft + ((e.gapLength - 1) shr 1)
    appendOutput($ans)
    outputBuffer.add '\n'
    qi += 1
  runningTotal = nextTotal
  ei += 1

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each query advances through `entries` once and descends one root gap to its midpoint.

## Complexity

Let `R <= 2 * N * log2(M)` be the total number of `(gapLength, rootIndex)` entries.

| phase | time | space |
|---|---|---|
| frequency build | `O(R)` | flat `entries` array |
| radix sort | `O(R)` | one scratch array of size `R` |
| query sweep | `O(R + Q log^2 M)` | `O(1)` extra |
| output | one flush per block | block buffer |

| measure | Big O |
|---|---|
| time | `O(N log M + Q log^2 M)` |
| space | `O(N log M)` |

Replacing nested bucket sequences and hash-table memoization with a single flat array and 3-pass radix sort cuts both runtime and memory dramatically.
