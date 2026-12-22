# FUPRCO — Funny programming contest (SPOJ)

Problem URL: https://www.spoj.com/problems/FUPRCO/

## Problem

You receive `N` contest rounds with start `a_i`, end `b_i`, and duration `c_i`. Each `c_i` exceeds half of `b_i - a_i`. Decide whether one unbroken block of length `c_i` fits inside every `[a_i, b_i]` without overlapping blocks.

### Input

- Line 1 holds the integer `N`.
- The next `N` lines each hold three integers: `a_i`, `b_i`, and `c_i`.

### Output

Print `YES` if a valid non-overlapping schedule exists, or `NO` otherwise, followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Round count `N` | `1 <= N <= 200000` |
| Time bounds | `0 <= a_i < b_i <= 1000000000` |
| Duration `c_i` | `(b_i - a_i) / 2 < c_i <= b_i - a_i` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Touching endpoints between two chosen blocks are allowed.

### Sample

Input:

```text
2
1 5 3
1 2 1
```

Output:

```text
YES
```

Input:

```text
2
1 5 3
2 3 1
```

Output:

```text
NO
```

## Idea

Think of a wooden plank sitting inside a slightly wider frame. A plank at least half the frame long always touches the midpoint. Every round forces Bob to touch its midpoint `(a_i + b_i) / 2`.

Sort all rounds by doubled midpoint `midSum = a_i + b_i` with a radix sort (a non-comparison sort over fixed digit chunks). Walk through equal-midpoint groups and place each block as early as possible, trying both orders on any pair sharing a midpoint.

Checking every permutation takes exponential time, whereas radix sorting by `midSum` and scanning once takes linear time in `N`.

## Why It Works

1. Any valid block `[x_i, x_i + c_i]` inside `[a_i, b_i]` satisfies `x_i <= b_i - c_i` and `x_i + c_i >= a_i + c_i`.
2. When `2 * c_i >= b_i - a_i`, the midpoint `(a_i + b_i) / 2` sits inside `[b_i - c_i, a_i + c_i]`.
3. Therefore, every valid schedule visits rounds in non-decreasing order of `midSum = a_i + b_i`.
4. At most two positive-length rounds can share one midpoint, one ending there and one starting there.
5. For one round, placing it at `max(currentTime, startTime)` finishes earliest among all valid schedules.
6. For two rounds sharing a midpoint, trying both orders and keeping the smaller finish time preserves feasibility.

This table maps each quantity to its role in the algorithm.

| Quantity | Meaning |
| --- | --- |
| `midSum = a_i + b_i` | Doubled midpoint that fixes the global round order |
| `chosenStart = max(currentTime, a_i)` | Earliest start time respecting the previous block and round start |
| `chosenEnd = chosenStart + c_i` | Finish time of the greedy placement; fails when `chosenEnd > b_i` |
| `groupSize = groupEnd - groupStart` | Number of active rounds sharing the current `midSum` |

Disjoint cores alone are not enough, as this generated trace confirms.

```text
=== YES case (sample 1) ===
  round 1: [1, 5], c=3, midSum=6, core=(2, 4)
  round 2: [1, 2], c=1, midSum=3, core=(1, 2)
  step 1: (1, 2, 1) midSum=3 -> start=1, end=2, end<=b: True
  step 2: (1, 5, 3) midSum=6 -> start=2, end=5, end<=b: True
=== Disjoint-core trap (NO) ===
  round 1: [0, 11], c=6, midSum=11, core=(5, 6)
  round 2: [4, 10], c=4, midSum=14, core=(6, 8)
  round 3: [3, 14], c=6, midSum=17, core=(8, 9)
  step 1: (0, 11, 6) midSum=11 -> start=0, end=6, end<=b: True
  step 2: (4, 10, 4) midSum=14 -> start=6, end=10, end<=b: True
  step 3: (3, 14, 6) midSum=17 -> start=10, end=16, end<=b: False
```

All coordinates and sums use signed `int64` arithmetic so negative values and values above `int32` never overflow. The program picks a 3-pass 11-bit sort for `[0, 2^33 - 1]` and switches to a 7-pass signed 64-bit sort otherwise.

## Code

Each block below comes verbatim from `solution.nim`.

Constants and record layout configure buffered IO, dual-width radix parameters, and 64-bit round storage.

```nim
const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  minusCode = 45
  fastRadixBits = 11
  fastRadixBuckets = 1 shl fastRadixBits
  fastRadixMask = fastRadixBuckets - 1
  fastRadixPasses = 3
  fastRadixLimit = 1'i64 shl 33
  fullRadixBits = 10
  fullRadixBuckets = 1 shl fullRadixBits
  fullRadixMask = fullRadixBuckets - 1
  fullRadixPasses = 7
  signFlipMask = 0x8000000000000000'u64

type
  ContestRound = object
    midSum: int64
    startTime: int64
    endTime: int64
    duration: int64
```

Storing `int64` fields prevents 32-bit truncation on wide coordinates and negative timestamps. `signFlipMask` maps signed 64-bit keys into ascending unsigned order for radix sorting.

Input reading and scanning load all bytes into one growing string and parse signed 64-bit integers.

```nim
proc readAllInput(): string =
  var capacity = readChunkBytes
  var inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > capacity:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= firstDigitCode and code <= lastDigitCode) or code == minusCode:
      break
    inc scanPos
  var negative = false
  if scanPos < totalLen and ord(inputData[scanPos]) == minusCode:
    negative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  if negative:
    result = -value
  else:
    result = value
```

`readAllInput` doubles capacity on demand to avoid extra copies, and `nextInt64` skips whitespace and honors leading minus signs. This phase runs in linear time over the input length.

Output helpers buffer text in fixed blocks before flushing to standard output.

```nim
proc appendBuffered(outputBuffer: var string, text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

`flushBlockBytes` equals `262144`, and `flushBuffer` writes the final short answer. Output cost is constant.

`fastRadixSortRounds` sorts non-negative keys below `2^33` in three 11-bit passes.

```nim
proc fastRadixSortRounds(rounds: var seq[ContestRound], roundCount: int) =
  var scratch = newSeq[ContestRound](roundCount)
  var counts: array[fastRadixBuckets, int]
  var shiftBits = 0
  for passIdx in 0 ..< fastRadixPasses:
    for bucketIdx in 0 ..< fastRadixBuckets:
      counts[bucketIdx] = 0
    if (passIdx and 1) == 0:
      for itemIdx in 0 ..< roundCount:
        let bucket = int((rounds[itemIdx].midSum shr shiftBits) and fastRadixMask)
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fastRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let bucket = int((rounds[itemIdx].midSum shr shiftBits) and fastRadixMask)
        let destPos = counts[bucket]
        scratch[destPos] = rounds[itemIdx]
        counts[bucket] = destPos + 1
    else:
      for itemIdx in 0 ..< roundCount:
        let bucket = int((scratch[itemIdx].midSum shr shiftBits) and fastRadixMask)
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fastRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let bucket = int((scratch[itemIdx].midSum shr shiftBits) and fastRadixMask)
        let destPos = counts[bucket]
        rounds[destPos] = scratch[itemIdx]
        counts[bucket] = destPos + 1
    shiftBits = shiftBits + fastRadixBits
  if (fastRadixPasses and 1) == 1:
    for itemIdx in 0 ..< roundCount:
      rounds[itemIdx] = scratch[itemIdx]
```

Alternating between `rounds` and `scratch` avoids extra copies, and the final copy restores the array after pass three. Cost is `O(3 * (N + 2048))`.

`fullRadixSortRounds` handles negative keys and keys at or above `2^33` across seven 10-bit passes.

```nim
proc fullRadixSortRounds(rounds: var seq[ContestRound], roundCount: int) =
  var scratch = newSeq[ContestRound](roundCount)
  var counts: array[fullRadixBuckets, int]
  var shiftBits = 0
  for passIdx in 0 ..< fullRadixPasses:
    for bucketIdx in 0 ..< fullRadixBuckets:
      counts[bucketIdx] = 0
    if (passIdx and 1) == 0:
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](rounds[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fullRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](rounds[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        let destPos = counts[bucket]
        scratch[destPos] = rounds[itemIdx]
        counts[bucket] = destPos + 1
    else:
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](scratch[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fullRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](scratch[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        let destPos = counts[bucket]
        rounds[destPos] = scratch[itemIdx]
        counts[bucket] = destPos + 1
    shiftBits = shiftBits + fullRadixBits
  if (fullRadixPasses and 1) == 1:
    for itemIdx in 0 ..< roundCount:
      rounds[itemIdx] = scratch[itemIdx]
```

Flipping the sign bit preserves full signed 64-bit ordering across 70 shifted bits. Cost is `O(7 * (N + 1024))`.

Placement helpers check one round or an ordered pair of rounds against the current finish time.

```nim
proc tryPlaceOne(roundItem: ContestRound, hasCurrent: bool, currentTime: int64,
                 nextTime: var int64): bool =
  let chosenStart =
    if hasCurrent and currentTime > roundItem.startTime: currentTime
    else: roundItem.startTime
  let chosenEnd = chosenStart + roundItem.duration
  if chosenEnd > roundItem.endTime:
    return false
  nextTime = chosenEnd
  result = true

proc tryPlacePair(firstRound, secondRound: ContestRound, hasCurrent: bool,
                  currentTime: int64, nextTime: var int64): bool =
  var middleTime: int64 = 0
  if not tryPlaceOne(firstRound, hasCurrent, currentTime, middleTime):
    return false
  result = tryPlaceOne(secondRound, true, middleTime, nextTime)
```

`hasCurrent` avoids clamping negative start times to zero on the first round. Each helper runs in `O(1)` time.

`solve` parses all rounds, selects the radix sort width, and checks every equal-`midSum` group.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let roundCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  if roundCount <= 0:
    appendBuffered(outputBuffer, "YES\n")
    flushBuffer(outputBuffer)
    return
  var rounds = newSeq[ContestRound](roundCount)
  var activeCount = 0
  var invalidInput = false
  var useFullRadix = false
  for roundIdx in 0 ..< roundCount:
    let startTime = nextInt64(inputData, scanPos)
    let endTime = nextInt64(inputData, scanPos)
    let duration = nextInt64(inputData, scanPos)
    if duration < 0 or endTime - startTime < duration:
      invalidInput = true
      break
    if duration == 0:
      continue
    let midSum = startTime + endTime
    if midSum < 0 or midSum >= fastRadixLimit:
      useFullRadix = true
    rounds[activeCount] = ContestRound(
      midSum: midSum,
      startTime: startTime,
      endTime: endTime,
      duration: duration
    )
    inc activeCount
  if invalidInput:
    appendBuffered(outputBuffer, "NO\n")
    flushBuffer(outputBuffer)
    return
  if activeCount == 0:
    appendBuffered(outputBuffer, "YES\n")
    flushBuffer(outputBuffer)
    return
  var alreadySorted = true
  for roundIdx in 1 ..< activeCount:
    if rounds[roundIdx].midSum < rounds[roundIdx - 1].midSum:
      alreadySorted = false
      break
  if not alreadySorted:
    if useFullRadix:
      fullRadixSortRounds(rounds, activeCount)
    else:
      fastRadixSortRounds(rounds, activeCount)
  var hasCurrent = false
  var currentTime: int64 = 0
  var possible = true
  var groupStart = 0
  while groupStart < activeCount:
    var groupEnd = groupStart + 1
    while groupEnd < activeCount and rounds[groupEnd].midSum == rounds[groupStart].midSum:
      inc groupEnd
    let groupSize = groupEnd - groupStart
    if groupSize == 1:
      var placedEnd: int64 = 0
      if not tryPlaceOne(rounds[groupStart], hasCurrent, currentTime, placedEnd):
        possible = false
        break
      currentTime = placedEnd
      hasCurrent = true
    elif groupSize == 2:
      var endFirstOrder: int64 = 0
      var endSecondOrder: int64 = 0
      let okFirst = tryPlacePair(rounds[groupStart], rounds[groupStart + 1],
                                 hasCurrent, currentTime, endFirstOrder)
      let okSecond = tryPlacePair(rounds[groupStart + 1], rounds[groupStart],
                                  hasCurrent, currentTime, endSecondOrder)
      if not okFirst and not okSecond:
        possible = false
        break
      if okFirst and okSecond:
        currentTime = if endFirstOrder < endSecondOrder: endFirstOrder else: endSecondOrder
      elif okFirst:
        currentTime = endFirstOrder
      else:
        currentTime = endSecondOrder
      hasCurrent = true
    else:
      possible = false
      break
    groupStart = groupEnd
  if possible:
    appendBuffered(outputBuffer, "YES\n")
  else:
    appendBuffered(outputBuffer, "NO\n")
  flushBuffer(outputBuffer)
```

Any zero-duration round is skipped after range validation, and any group of three or more fails immediately. For groups of two, picking the smaller valid end time keeps future slack maximized.

## Complexity

Total time is linear in input size and round count `N`, and memory grows linearly with `N`.

This table summarizes time and space cost for every phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and scan | `O(L)` | `O(L)` |
| Fast radix sort (`B = 2048`) | `O(3 * (N + B))` | `O(N + B)` |
| Full 64-bit fallback (`B = 1024`) | `O(7 * (N + B))` | `O(N + B)` |
| Midpoint-group DP scan | `O(N)` | `O(1)` |
| Output buffering | `O(1)` | `O(1)` |
| Total | `O(L + N)` | `O(L + N)` |

Here `L` is the input byte length (`<= 6.4 MB`) and `N <= 200000`. A naive backtracking search tries up to `N!` orderings, which collapses immediately past small inputs.

Overall, dual-width radix sorting plus midpoint-group placement handles strict, exact-half, negative, and 64-bit inputs inside the 100 ms limit.
