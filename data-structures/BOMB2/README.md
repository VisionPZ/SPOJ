# BOMB2 — Bombing (SPOJ)

<https://www.spoj.com/problems/BOMB2/>

## Problem

A 2D plane holds `N` enemy bases at integer coordinates `(x, y)` and receives `M` ordered line bombs. Each bomb clears every remaining base on `x = d` (`c = 0`) or `y = d` (`c = 1`). Report how many bases each bomb destroys.

Multiple test cases appear in one stream, ending at `N = M = 0`. For each case, print `M` lines with the destroyed count per bomb, followed by one blank line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Bases per case | `0 <= N <= 100,000` |
| Bombers per case | `0 <= M <= 100,000` |
| Axis type `c` | `0` (vertical `x = d`) or `1` (horizontal `y = d`) |
| Bomb line `d` | `-1,000,000,000 <= d <= 1,000,000,000` |
| Termination | `N = M = 0` |
| Judge limit | 1000 ms, 50000 B source, 1536 MB memory |

Up to 100,000 bases and 100,000 bombs per case rule out scanning every base on every bomb.

The sample case:

```
3 2
1 2
1 3
2 3
0 1
1 3
0 0
```

```
2
1
```

## Idea

Each base falls to the earliest bomb on its column or its row, like crossing names off a checklist on the first call. Pack coordinates with indices, run radix sort on both lists, and walk them with two pointers to find each base's earliest hit.

Checking every base per bomb takes `O(N * M)` steps and times out at `10^10` pairs. The offline sweep cuts each case to linear radix passes and one linear scan.

## Why It Works

Four facts make the offline sweep exact.

1. A base at `(x, y)` vanishes once, on the smallest bomb index hitting `x` or `y`.
2. Duplicate bases at the same `(x, y)` each hold their own `baseId`, so every copy counts toward the same earliest bomb.
3. Duplicate bombs on the same line never score after the first, because `keepEarliestPerCoord` keeps only the smallest `bomberIndex`.
4. Any base coordinate outside signed 32-bit range can never match a bomb in `[-10^9, 10^9]`, so skipping it keeps the result exact.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `coordOffset` | `2147483648` shift mapping signed 32-bit coordinates into `[0, 2^32 - 1]` |
| `indexBits` | `20` low bits storing `baseId` or `bomberIndex` up to `1,048,575` |
| `firstHitBomber` | earliest bomb index hitting each base, initialized to `bomberCount` |
| `destroyedCount` | tally of bases credited to each `bomberIndex` |

Every 32-bit shifted coordinate and 20-bit index fit in bits `0..51` of one unsigned 64-bit integer.

A script-traced worked example from `gen.py`:

```
firstX = {1: 0}, firstY = {3: 1}
base (1, 2): hx=0, hy=2 -> bomber 0
base (1, 3): hx=0, hy=1 -> bomber 0
base (2, 3): hx=2, hy=1 -> bomber 1
destroyed = [2, 1]
```

Two bases credit bomb `0` and one base credits bomb `1`, matching the sample output.

## Code

**Packed constants.** These constants define the 52-bit `(shiftedCoord, index)` layout and 11-bit radix passes.

```nim
const
  flushBlockBytes = 1 shl 18
  indexBits = 20
  indexMask = (1'u64 shl indexBits) - 1'u64
  radixBits = 11
  radixSize = 1 shl radixBits
  radixMask = uint64(radixSize - 1)
  topRadixSize = 1 shl (32 - 2 * radixBits)
  topRadixMask = uint64(topRadixSize - 1)
  coordOffset = 2147483648'i64
  minCoord32 = -2147483648'i64
  maxCoord32 = 2147483647'i64
  asciiZero = 48
```

Shift widths `11`, `11`, and `10` cover all `32` coordinate bits. Twenty low bits hold up to `1,048,575` indices, leaving wide headroom above `100,000`.

**Fast signed scanner.** This function reads the next signed 64-bit integer directly from `inputData`.

```nim
proc readNextInt64(data: string, pos: var int, ok: var bool): int64 =
  let dataLen = data.len
  while pos < dataLen:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    pos += 1
  if pos >= dataLen:
    ok = false
    return 0
  var sign = 1'i64
  if data[pos] == '-':
    sign = -1'i64
    pos += 1
  elif data[pos] == '+':
    pos += 1
  var value = 0'i64
  while pos < dataLen:
    let ch = data[pos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + int64(ord(ch) - asciiZero)
    pos += 1
  ok = true
  return value * sign
```

Skipping non-digit bytes handles blank lines, tabs, extra spaces, and CRLF endings without extra splits. It parses negative coordinates and sets `ok` to `false` at EOF in `O(input bytes)`.

**Coordinate radix sort.** This routine sorts packed entries by their upper 32-bit shifted coordinate.

```nim
proc sortByCoord(items: var seq[uint64]) =
  let count = items.len
  if count <= 1:
    return
  if count <= 64:
    for rightIndex in 1..<count:
      let current = items[rightIndex]
      let currentKey = current shr indexBits
      var leftIndex = rightIndex - 1
      while leftIndex >= 0 and (items[leftIndex] shr indexBits) > currentKey:
        items[leftIndex + 1] = items[leftIndex]
        leftIndex -= 1
      items[leftIndex + 1] = current
    return
  if radixScratch.len < count:
    radixScratch.setLen(count)

  for bucketIndex in 0..<radixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((items[itemIndex] shr indexBits) and radixMask)
    radixBuckets[keyPart] += 1
  var runningSum = 0
  for bucketIndex in 0..<radixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = items[itemIndex]
    let keyPart = int((entry shr indexBits) and radixMask)
    radixScratch[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  let shiftMid = indexBits + radixBits
  for bucketIndex in 0..<radixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((radixScratch[itemIndex] shr shiftMid) and radixMask)
    radixBuckets[keyPart] += 1
  runningSum = 0
  for bucketIndex in 0..<radixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = radixScratch[itemIndex]
    let keyPart = int((entry shr shiftMid) and radixMask)
    items[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  let shiftTop = indexBits + 2 * radixBits
  for bucketIndex in 0..<topRadixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((items[itemIndex] shr shiftTop) and topRadixMask)
    radixBuckets[keyPart] += 1
  runningSum = 0
  for bucketIndex in 0..<topRadixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = items[itemIndex]
    let keyPart = int((entry shr shiftTop) and topRadixMask)
    radixScratch[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  for itemIndex in 0..<count:
    items[itemIndex] = radixScratch[itemIndex]
```

Arrays up to `64` items skip bucket clearing via insertion sort, keeping tiny cases fast. Larger arrays run three fixed passes (`11`, `11`, and `10` bits) with zero hash-collision risk in `O(count + 2048)`.

**Query deduplication.** This pass keeps only the earliest `bomberIndex` for each distinct coordinate.

```nim
proc keepEarliestPerCoord(queries: var seq[uint64]) =
  let count = queries.len
  if count <= 1:
    return
  var writeIndex = 0
  var readIndex = 0
  while readIndex < count:
    let currentKey = queries[readIndex] shr indexBits
    var earliestBomber = queries[readIndex] and indexMask
    readIndex += 1
    while readIndex < count and (queries[readIndex] shr indexBits) == currentKey:
      let candidate = queries[readIndex] and indexMask
      if candidate < earliestBomber:
        earliestBomber = candidate
      readIndex += 1
    queries[writeIndex] = (currentKey shl indexBits) or earliestBomber
    writeIndex += 1
  queries.setLen(writeIndex)
```

`readIndex` walks each equal-key run while `writeIndex` compacts unique lines in place. This avoids re-scanning repeated bombs on the same line during the base sweep.

**Axis sweep.** This procedure sorts both lists on one axis and records earlier hits into `firstHit`.

```nim
proc applyAxisBombs(bases: var seq[uint64], queries: var seq[uint64],
                    firstHit: var seq[int32]) =
  if bases.len == 0 or queries.len == 0:
    return
  sortByCoord(bases)
  sortByCoord(queries)
  keepEarliestPerCoord(queries)
  let queryCount = queries.len
  var queryIndex = 0
  for basePos in 0..<bases.len:
    let baseEntry = bases[basePos]
    let baseCoord = baseEntry shr indexBits
    while queryIndex < queryCount and
        (queries[queryIndex] shr indexBits) < baseCoord:
      queryIndex += 1
    if queryIndex < queryCount and
        (queries[queryIndex] shr indexBits) == baseCoord:
      let bomberIndex = int32(queries[queryIndex] and indexMask)
      let baseId = int(baseEntry and indexMask)
      if bomberIndex < firstHit[baseId]:
        firstHit[baseId] = bomberIndex
```

`basePos` and `queryIndex` advance monotonically across both sorted arrays in one pass. Comparing `bomberIndex < firstHit[baseId]` ensures each base credits the earliest bomb across both axes.

**Case loop.** The main loop reuses global buffers across test cases, applies both sweeps, and tallies hits.

```nim
  if bomberCount > 0:
    destroyedCount.setLen(bomberCount)
    for bomberIndex in 0..<bomberCount:
      destroyedCount[bomberIndex] = 0

    if baseCount > 0:
      let sentinel = int32(bomberCount)
      firstHitBomber.setLen(baseCount)
      for baseId in 0..<baseCount:
        firstHitBomber[baseId] = sentinel

      applyAxisBombs(baseXEntries, queryXEntries, firstHitBomber)
      applyAxisBombs(baseYEntries, queryYEntries, firstHitBomber)

      for baseId in 0..<baseCount:
        let hit = firstHitBomber[baseId]
        if hit < sentinel:
          destroyedCount[int(hit)] += 1

    for bomberIndex in 0..<bomberCount:
      appendIntLine(destroyedCount[bomberIndex])
  appendBlankLine()
```

Initializing `firstHitBomber` to `bomberCount` marks unhit bases with a sentinel outside valid indices. Zeroing `destroyedCount` each case prevents stale totals from leaking across test cases.

## Complexity

Let `R = 2048` be the radix bucket count per pass.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Pack bases and bombs | `O(N + M)` | `O(N + M)` |
| Axis radix sort and dedup | `O(N + M + R)` | `O(N + M + R)` |
| Two-pointer sweep and tally | `O(N + M)` | `O(N + M)` |
| Buffered output | one write per `flushBlockBytes` block | `flushBlockBytes` |

Reusing global arrays avoids per-case heap churn and finishes a full case in linear time.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(N + M + R)` |
| Space | `O(N + M + R)` |

Simulating each bomb against all remaining bases takes `O(N * M)` time. Packing coordinates with 11-bit radix passes keeps both speed and memory strictly linear.
