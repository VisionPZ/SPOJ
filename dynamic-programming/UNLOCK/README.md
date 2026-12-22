# UNLOCK — Unlock the Cellphone (SPOJ)

https://www.spoj.com/problems/UNLOCK/

## Problem

A grid of dots forms a phone lock keypad. Each dot is ordinary (must be visited once and may be crossed later), forbidden (never touched or crossed), or inactive (never touched but always crossable). Count the distinct swipe patterns that visit every ordinary dot exactly once.

Input repeats until EOF. Each test case starts with two integers `rowCount` and `colCount`, followed by `rowCount` lines of `colCount` integers from `{0, 1, 2}`. Value `0` marks an ordinary dot, `1` marks a forbidden dot, and `2` marks an inactive dot.

Output prints one integer per test case on its own line. Each integer equals the exact number of valid unlock patterns for that keypad.

This table lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Grid rows and columns | `1` to `5` each |
| Ordinary dots (`0`) | `1` to `16` |
| Cell codes | `0` ordinary, `1` forbidden, `2` inactive |
| Test cases | Until EOF |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000` bytes |

Every valid pattern fits inside a signed 64-bit integer because `16!` is well below `2^63`.

Sample input:

```text
2 2
0 0
0 0
3 3
0 0 0
0 2 1
0 0 0
```

Sample output:

```text
24
2140
```

## Idea

Think of a dot keypad as a board where a rubber band snaps between pegs. A move cannot cross a forbidden dot, and every ordinary dot crossed must already be visited.

Bitmask dynamic programming (DP) stores how many patterns end at each dot for each visited subset. Trying every permutation checks up to `16!` orders, which is far too slow. Bitmask DP groups orders sharing the same visited set and endpoint, leaving at most `2^16 * 16 = 1,048,576` states.

Splitting moves into direct neighbors and conditional jumps keeps each transition cheap. Most pairs have no ordinary dot between them, so one bitwise mask handles them immediately. A canonical symmetry key (D4 dihedral transform) also caches identical, rotated, reflected, or transposed grids.

## Why It Works

1. **Lattice points on a segment.** Moving from `(r1, c1)` to `(r2, c2)` crosses another grid dot exactly when `g = gcd(|r2 - r1|, |c2 - c1|) > 1`. The intermediate dots sit at `(r1 + step * dr / g, c1 + step * dc / g)` for `step = 1 .. g - 1`.
2. **Static edge rules.** Forbidden dots (`1`) permanently block a pair. Inactive dots (`2`) impose no requirement. Ordinary dots (`0`) between `u` and `v` form a fixed bitmask `reqMask` that must be a subset of `visitedMask`.
3. **Optimal substructure.** Extending a pattern ending at `fromIdx` to an unvisited dot `toIdx` depends only on `fromIdx` and `visitedMask`. Order inside `visitedMask` does not affect future legality.
4. **Disconnected early exit.** Let `allAdj` keep every pair not blocked by a forbidden dot. If breadth-first search from dot `0` misses any ordinary dot, no complete pattern exists and the answer is `0`.
5. **Dihedral invariance.** Rotations, flips, and matrix transposes preserve grid collinearity and cell types. Taking the minimum 56-bit packed key over all eight transforms reuses answers for symmetric grids.
6. **Non-negative overflow margin.** At most `16` ordinary dots exist, so total patterns never exceed `16! = 20,922,789,888,000`. Signed 64-bit `int64` holds up to `9.22 * 10^18` without overflow.

This table summarizes each term used in the DP recurrence.

| Term | Meaning |
| :--- | :--- |
| `visitedMask` | Bitmask of ordinary dots already touched |
| `dpTable[(visitedMask << 4) + endIdx]` | Pattern count ending at `endIdx` after visiting `visitedMask` |
| `directAdj[fromIdx]` | Unblocked targets with no ordinary dot strictly between |
| `condTargetBit`, `condReqMask` | Unblocked targets requiring all bits in `condReqMask` visited |
| `fullMask` | `(1 << ordCount) - 1`, all ordinary dots visited |

A move from `fromIdx` to `toIdx` is valid when `toIdx` is outside `visitedMask` and all bits of `reqMask` lie inside `visitedMask`.

Worked example on the `1 x 3` grid `0 0 0` (`dot 0`, `dot 1`, `dot 2`):

- Direct moves: `0 -> 1`, `1 -> 0`, `1 -> 2`, and `2 -> 1`.
- Conditional moves: `0 -> 2` requires `{1}` visited, and `2 -> 0` requires `{1}` visited.
- Single-dot masks (`bit 0, bit 1, bit 2`): `100` ends at `0` (`1`), `010` ends at `1` (`1`), `001` ends at `2` (`1`).
- Two-dot masks: `110` gives `0` (`1`) and `1` (`1`); `011` gives `1` (`1`) and `2` (`1`); `101` is unreachable because `1` is unvisited.
- Full mask `111`: reach dot `2` from `110` at `1` (`1`) or by jumping from `0` (`1`). Reach dot `0` from `011` at `1` (`1`) or by jumping from `2` (`1`).
- Total patterns: `2 + 2 = 4`.

Reversing a valid pattern can be illegal. Pattern `1 -> 0 -> 2` jumps over visited dot `1`, while its reverse `2 -> 0 -> 1` cannot jump over unvisited dot `1`.

## Code

Bulk input reads stdin once into a single string, and the scanner reads non-negative integers without token splitting.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(65536)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= dataLen:
    return false
  var accumulator = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    accumulator = accumulator * 10 + (int(ch) - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

`readAllInput` appends a newline after each line so adjacent lines never merge. `readNextInt` skips spaces, tabs, carriage returns, and blank lines in linear time. Non-negative digit scanning works because every input value sits in `0..5`.

The symmetry helper packs grid dimensions and cell codes into one 64-bit canonical key across all eight dihedral transforms.

```nim
proc canonicalGridKey(rowCount, colCount: int): uint64 =
  var bestKey = not 0'u64
  for transformIdx in 0 ..< 8:
    let useTranspose = (transformIdx and 4) != 0
    let flipRow = (transformIdx and 2) != 0
    let flipCol = (transformIdx and 1) != 0
    let outRows = if useTranspose: colCount else: rowCount
    let outCols = if useTranspose: rowCount else: colCount
    var keyValue = (uint64(outRows) shl 53) or (uint64(outCols) shl 50)
    var bitShift = 0
    for rowIdx in 0 ..< outRows:
      let mappedRow = if flipRow: outRows - 1 - rowIdx else: rowIdx
      for colIdx in 0 ..< outCols:
        let mappedCol = if flipCol: outCols - 1 - colIdx else: colIdx
        let srcRow = if useTranspose: mappedCol else: mappedRow
        let srcCol = if useTranspose: mappedRow else: mappedCol
        let cellVal = gridCells[srcRow * colCount + srcCol]
        keyValue = keyValue or (uint64(cellVal) shl bitShift)
        bitShift += 2
    if keyValue < bestKey:
      bestKey = keyValue
  result = bestKey
```

`not 0'u64` initializes the maximum unsigned 64-bit value safely. Dimensions take bits `50..55` and up to `25` two-bit cells take bits `0..49`. This step costs constant time per grid.

Edge construction classifies every ordered pair of ordinary dots using the greatest common divisor of row and column deltas.

```nim
      let rowDelta = ordRow[toIdx] - ordRow[fromIdx]
      let colDelta = ordCol[toIdx] - ordCol[fromIdx]
      let stepTotal = computeGcd(rowDelta, colDelta)
      let rowStep = rowDelta div stepTotal
      let colStep = colDelta div stepTotal
      var isBlocked = false
      var reqMask = 0'i32
      for stepIdx in 1 ..< stepTotal:
        let midRow = ordRow[fromIdx] + rowStep * stepIdx
        let midCol = ordCol[fromIdx] + colStep * stepIdx
        let midPos = midRow * colCount + midCol
        let midType = gridCells[midPos]
        if midType == 1:
          isBlocked = true
          break
        elif midType == 0:
          reqMask = reqMask or (1'i32 shl cellOrdinal[midPos])
```

The inner loop walks `1 ..< stepTotal`, checking only strictly interior lattice points. Encountering code `1` aborts immediately so forbidden cells always block the jump. Building all edges runs in `O(ordCount^2 * max(rowCount, colCount))` time.

Before clearing the DP table, a bitmask breadth-first search rejects disconnected graphs in microseconds.

```nim
  let stateCount = 1 shl ordCount
  let fullMask = int32(stateCount - 1)
  var reachMask = 1'i32
  var frontierMask = 1'i32
  while frontierMask != 0:
    let lowBit = frontierMask and -frontierMask
    frontierMask = frontierMask xor lowBit
    let curIdx = countTrailingZeros(uint32(lowBit))
    let nextReach = allAdj[curIdx] and (fullMask xor reachMask)
    reachMask = reachMask or nextReach
    frontierMask = frontierMask or nextReach

  if reachMask != fullMask:
    cacheUsed[slotIdx] = true
    cacheKeys[slotIdx] = keyValue
    cacheValues[slotIdx] = 0
    return 0
```

`allAdj` ignores visit requirements, so unreachability proves no valid pattern can exist. Checking `reachMask != fullMask` also caches the zero answer.

The main loop pushes counts forward over bitmasks, iterating only set bits in `visitedMask` and valid targets.

```nim
  zeroMem(addr dpTable[0], stateCount * maxOrdinary * 8)
  for startIdx in 0 ..< ordCount:
    dpTable[((1 shl startIdx) shl 4) + startIdx] = 1

  for visitedMask in 1'i32 ..< fullMask:
    let baseOffset = int(visitedMask) shl 4
    let unvisitedMask = fullMask xor visitedMask
    var activeMask = visitedMask
    while activeMask != 0:
      let fromBit = activeMask and -activeMask
      activeMask = activeMask xor fromBit
      let fromIdx = countTrailingZeros(uint32(fromBit))
      let waysCount = dpTable[baseOffset + fromIdx]
      if waysCount == 0:
        continue
      var candidateMask = unvisitedMask and directAdj[fromIdx]
      let entryTotal = condCount[fromIdx]
      for entryIdx in 0 ..< entryTotal:
        let targetBit = condTargetBit[fromIdx][entryIdx]
        if (unvisitedMask and targetBit) != 0:
          let requiredMask = condReqMask[fromIdx][entryIdx]
          if (visitedMask and requiredMask) == requiredMask:
            candidateMask = candidateMask or targetBit
      while candidateMask != 0:
        let nextBit = candidateMask and -candidateMask
        candidateMask = candidateMask xor nextBit
        let toIdx = countTrailingZeros(uint32(nextBit))
        dpTable[(int(visitedMask or nextBit) shl 4) + toIdx] += waysCount
```

`zeroMem` clears only the prefix needed for `ordCount`, avoiding wasted work on smaller grids. Skipping zero `waysCount` states avoids useless inner iterations. Shifting by `4` indexes rows without integer multiplication.

Output writes accumulate in one buffer and flush in `256 KiB` blocks with a final flush at EOF.

```nim
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Reusing `outputBuffer` with `setLen 0` avoids repeated allocations. One final check guarantees trailing answers reach stdout.

## Complexity

Let `k` be the number of ordinary dots (`1 <= k <= 16`), and let `s = max(rowCount, colCount) <= 5`.

This table lists time and space per phase for one non-cached grid.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(rowCount * colCount)` | `O(input bytes)` |
| Canonical key and cache lookup | `O(rowCount * colCount)` | `O(1)` (`16384` fixed slots) |
| Edge construction | `O(k^2 * s)` | `O(k^2)` |
| Connectivity check | `O(k)` | `O(1)` |
| Bitmask DP | `O(k^2 * 2^k)` | `O(k * 2^k)` |
| Buffered output | `O(digits)` | `O(1)` (`256 KiB` block) |
| Total per grid | `O(k^2 * 2^k)` | `O(k * 2^k)` |

At `k = 16`, the static DP table holds `65,536 * 16 = 1,048,576` `int64` entries (`8 MiB`), and the fixed cache holds `16,384` slots.

A naive permutation search takes `O(k! * k)` time, which hits `3.3 * 10^14` steps at `k = 16`. Bitmask DP cuts that work to at most `3.9 * 10^6` transitions per grid.
