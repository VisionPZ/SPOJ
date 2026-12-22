# BLOCKDRO — Block Drop (SPOJ)

https://www.spoj.com/problems/BLOCKDRO/

## Problem

You stand on a grid of stone islands, each with an integer height.
Each jump moves one or two cells along a row or column to an island of height at least one.
Leaving an island lowers its height by one, and height zero sinks it permanently.

Count all jump sequences from the start cell to the finish cell.
Every other island must end at height zero, and the finish cell must end at height one.

Input starts with `t`, the number of test cases.
Each case gives grid dimensions `N` and `M`, start coordinates `(sx, sy)`, finish coordinates `(fx, fy)`, and `N` rows of `M` heights.
Output one integer per test case on its own line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | Up to 5 per file |
| Grid dimensions `N, M` | 3 to 8 (official tests) |
| Total jumps `J` | 15 to 25 (official tests) |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

The official generator starts at `(fx, fy)` with height 1 and performs 15 to 25 valid jumps, adding one stone on each landing.

Sample input:

```
1
3 3
3 1
3 1
1 0 0
3 1 1
3 1 1
```

Sample output:

```
152
```

## Idea

Meet in the middle (searching from both ends toward the center) is like two teams digging a tunnel from opposite sides.
We turn island heights into required departure counts and pack them into one 32-bit mask.
Then we run balanced bidirectional dynamic programming (layer-by-layer state counting) inside per-cell hash maps.

Each step costs constant average time per reachable state.
A naive search without memoization explores up to `8^J` walks.
Expanding the smaller frontier first cuts the peak state count sharply on 25-jump grids.

## Why It Works

1. Let `requiredDepartures[i]` equal `height[i]` for every active island, minus 1 at `finishIndex`.
   Any valid walk leaves each island `i` exactly `requiredDepartures[i]` times and ends on `finishIndex` with height 1.
2. You never enter a sunken non-finish island automatically.
   If a walk enters island `i != finishIndex`, its remaining departures must still be at least 1, so its height is at least 1.
3. The finish island stays above water until the final stop because its height equals its remaining departures plus 1.
4. For every integer `d >= 1`, the binary width of `d` is at most `d`.
   When total jumps `J <= 31`, all packed departure counts fit inside one 32-bit unsigned integer with zero carries between fields.
5. Splitting a walk of length `J` at its last edge `(u, v)` pairs a forward prefix with a backward suffix.
   Subtracting the forward mask from `fullMask` gives the exact complement mask without borrows because every field stays at or below its cap.
6. Each half runs at most 19 steps (`maxHalfSteps`), so every half count stays below `8^19 < 2^57`, fitting safely in `uint64`.
   The final join multiplies two `uint64` counts into a 128-bit accumulator (`CountPair`), which handles any count up to `2^128 - 1`.
7. Shortest-path distances from `startIndex` and `finishIndex` prune any cell that cannot reach the endpoint within the remaining jumps.

This table defines every term used in the counting formulas.

| Term | Meaning |
| --- | --- |
| `activeCellCount` | Number of cells with initial height above zero |
| `requiredDepartures[i]` | Departures needed from active island `i` |
| `totalJumps` | Sum of `requiredDepartures[i]` over all active islands |
| `fullMask` | Packed bitfield containing every `requiredDepartures[i]` |
| `distToFinish[i]` | Fewest jumps from island `i` to `finishIndex` |
| `distFromStart[i]` | Fewest jumps from `startIndex` to island `i` |
| `CountPair` | 128-bit unsigned sum `(highPart, lowPart)` |

Every valid path contributes exactly once to the join sum across the meeting edge.

For the sample input, the 7 active cells in row-major order are `(1,1)`, `(2,1)`, `(2,2)`, `(2,3)`, `(3,1)`, `(3,2)`, and `(3,3)`.
Their required departures are `[1, 3, 1, 1, 2, 1, 1]`, giving `totalJumps = 10` starting and ending at `(3,1)`.

This table traces the frontier sizes produced by the balanced bidirectional search on the sample.

| Layer | States | Total partial walks |
| --- | --- | --- |
| `F0` | 1 | 1 |
| `B0` | 1 | 1 |
| `F1` | 4 | 4 |
| `B1` | 4 | 4 |
| `F2` | 12 | 12 |
| `B2` | 12 | 12 |
| `F3` | 30 | 32 |
| `B3` | 30 | 32 |
| `F4` | 67 | 84 |
| `B4` | 67 | 84 |
| `F5` | 100 | 170 |

Joining `F5` with `B4` across every edge `(u, v)` yields 152 complete walks.
One match is edge `(1,1) -> (2,1)`, adding `2 * 2 = 4` walks.
Its forward departures are `(0, 2, 1, 1, 1, 0, 0)` and its backward departures are `(0, 1, 0, 0, 1, 1, 1)`.

## Code

Per-cell open-addressing hash map storing packed masks and 64-bit counts:

```nim
proc addStateCount(bucket: var BucketMap; stateKey: uint32; deltaCount: uint64) {.inline.} =
  if bucket.entryCount * 10 >= bucket.slots.len * 7:
    expandBucketMap(bucket)
  var probe = mixStateKey(stateKey) and bucket.slotMask
  while true:
    let existingKey = bucket.slots[int(probe)].packedKey
    if existingKey == stateKey:
      bucket.slots[int(probe)].pathCount += deltaCount
      return
    if existingKey == emptyKey:
      bucket.slots[int(probe)].packedKey = stateKey
      bucket.slots[int(probe)].pathCount = deltaCount
      bucket.activeSlots.add(int32(probe))
      inc bucket.entryCount
      return
    probe = (probe + 1'u32) and bucket.slotMask
```

Each bucket grows at 70 percent load and tracks `activeSlots` so clearing resets only occupied entries.
Using `emptyKey = 0xFFFFFFFF'u32` removes a separate occupancy array and keeps keys and counts side by side.
Expected cost is O(1) per insert.

Bitfield packing for departure counts:

```nim
  var capMasks = newSeq[uint32](activeCellCount)
  var stepValues = newSeq[uint32](activeCellCount)
  var fieldMasks = newSeq[uint32](activeCellCount)
  var bitShift = 0
  var fullMask = 0'u32
  for cellIndex in 0 ..< activeCellCount:
    let width = countBitsNeeded(requiredDepartures[cellIndex])
    capMasks[cellIndex] = uint32(requiredDepartures[cellIndex]) shl bitShift
    if width > 0:
      stepValues[cellIndex] = 1'u32 shl bitShift
      fieldMasks[cellIndex] = ((1'u32 shl width) - 1'u32) shl bitShift
      fullMask = fullMask or capMasks[cellIndex]
    bitShift += width
```

This loop packs each island count tightly without wasting bits on zero-departure finish cells.
Checking `(mask and cellField) < cellCap` prevents overflow into neighboring fields.
Cost is O(`activeCellCount`).

Balanced bidirectional expansion loop:

```nim
  while forwardSteps + backwardSteps < totalJumps - 1:
    if forwardTotal == 0 or backwardTotal == 0:
      return
    let expandForward =
      (forwardTotal <= backwardTotal and forwardSteps < maxHalfSteps) or
      (backwardSteps >= maxHalfSteps)
    if expandForward:
      for cellIndex in 0 ..< activeCellCount:
        clearBucketMap(nextMaps[cellIndex])
      let remainingAfterStep = totalJumps - forwardSteps - 1
      for cellIndex in 0 ..< activeCellCount:
        let cellField = fieldMasks[cellIndex]
        let cellCap = capMasks[cellIndex]
        let cellStep = stepValues[cellIndex]
        for slotIndex in forwardMaps[cellIndex].activeSlots:
          let entry = forwardMaps[cellIndex].slots[int(slotIndex)]
          if (entry.packedKey and cellField) < cellCap:
            let nextMask = entry.packedKey + cellStep
            for neighborIndex in adjacency[cellIndex]:
              if distToFinish[neighborIndex] <= remainingAfterStep:
                if (nextMask and fieldMasks[neighborIndex]) < capMasks[neighborIndex] or
                    neighborIndex == finishIndex:
                  addStateCount(nextMaps[neighborIndex], nextMask, entry.pathCount)
      swap(forwardMaps, nextMaps)
      forwardTotal = 0
      for cellIndex in 0 ..< activeCellCount:
        forwardTotal += forwardMaps[cellIndex].entryCount
      inc forwardSteps
```

The loop stops one step short of `totalJumps` to skip allocating the largest layer.
The `maxHalfSteps = 19` guard prevents `uint64` overflow inside a single half.
Each transition checks reachability with `distToFinish` and skips dead non-finish cells.

Direct final join using 128-bit accumulation:

```nim
  if forwardTotal <= backwardTotal:
    for cellIndex in 0 ..< activeCellCount:
      let cellField = fieldMasks[cellIndex]
      let cellCap = capMasks[cellIndex]
      let cellStep = stepValues[cellIndex]
      for slotIndex in forwardMaps[cellIndex].activeSlots:
        let entry = forwardMaps[cellIndex].slots[int(slotIndex)]
        if (entry.packedKey and cellField) < cellCap:
          let complementMask = fullMask - (entry.packedKey + cellStep)
          for neighborIndex in adjacency[cellIndex]:
            let matchCount = findStateCount(backwardMaps[neighborIndex], complementMask)
            if matchCount != 0'u64:
              addProductCount(result, entry.pathCount, matchCount)
```

For each forward state at `cellIndex`, the code advances one departure and subtracts from `fullMask` to obtain the exact backward state.
Probing `backwardMaps[neighborIndex]` avoids building a final hash table.
Cost is O(total states times average degree).

128-bit multiply-accumulate helper:

```nim
proc addProductCount(total: var CountPair; leftCount, rightCount: uint64) {.inline.} =
  let leftLow = leftCount and lowWordMask
  let leftHigh = leftCount shr 32
  let rightLow = rightCount and lowWordMask
  let rightHigh = rightCount shr 32
  let partZero = leftLow * rightLow
  let partOne = leftLow * rightHigh
  let partTwo = leftHigh * rightLow
  let partThree = leftHigh * rightHigh
  let middleSum = (partZero shr 32) + (partOne and lowWordMask) + (partTwo and lowWordMask)
  let prodLow = (partZero and lowWordMask) or (middleSum shl 32)
  let prodHigh = partThree + (partOne shr 32) + (partTwo shr 32) + (middleSum shr 32)
  let updatedLow = total.lowPart + prodLow
  let carry = if updatedLow < prodLow: 1'u64 else: 0'u64
  total.lowPart = updatedLow
  total.highPart = total.highPart + prodHigh + carry
```

Splitting each 64-bit operand into 32-bit halves computes an exact 128-bit product using standard integer operations.
This avoids overflow even when the total count exceeds `2^64 - 1`.
Cost is O(1).

Bulk input scanner and buffered output writer:

```nim
proc readNextInt(inputData: string; scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < dataLength and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value
```

Reading all lines into `inputData` once avoids repeated stream overhead and handles blank lines, tabs, and CRLF line endings.
Output appends to `outputBuffer` and flushes in 256 KiB blocks (`flushBlockBytes = 1 shl 18`).
Cost is O(input bytes + output bytes).

## Complexity

Let `K` be the active island count and `J` be `totalJumps`.
Let `D <= 8` be the maximum degree and `S` be the peak state count in one frontier.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Parse input and build graph | O(N * M) | O(N * M) |
| Two breadth-first distance passes | O(K * D) | O(K) |
| Balanced bidirectional DP | O(J * S * D) worst-case bound; smaller across early layers | O(S) |
| Final join over meeting edge | O(S * D) | O(1) |
| Total per test case | O(N * M + sum over layers of frontier size * D) | O(N * M + S) |

Each half visits only reachable states of length up to `ceil(J / 2)`.
The frontier size `S` never exceeds `prod(requiredDepartures[i] + 1)`.

A naive recursive search takes O(`D^J`) time, which reaches `8^25` steps in the worst case.
Meet in the middle with packed bitfields and per-cell hash maps keeps the solver fast and exact.
