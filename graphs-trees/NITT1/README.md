# NITT1 — My Reaction when there is no internet connection (SPOJ)

https://www.spoj.com/problems/NITT1/

## Problem

You receive a string describing which of three routers (`1`, `2`, or `3`) connects to each room along a floor. You must rearrange the router labels without changing how many rooms each router holds, while forbidding three adjacent rooms with the same router. Report the largest count of rooms that keep their original router, or `-1` if no valid layout exists.

- **Input:** An integer `T`, followed by `T` strings `x` made of characters `1`, `2`, and `3`.
- **Output:** For each string, print one integer: the maximum number of unchanged positions, or `-1` when impossible.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
|---|---|
| Test cases `T` | `<= 40` |
| String length `n` | `<= 50` |
| Router labels | `1`, `2`, `3` |
| Time limit | `1000 ms` (minimum of `1s-3s`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Each string preserves its exact router counts across any sequence of swaps.

### Sample

```text
Input:
2
111222333
11111111322

Output:
6
7
```

## Idea

Fill the hallway left to right like placing colored tiles from three fixed trays, never laying three matching tiles in a row. Dynamic programming (storing the best score for each partial state instead of repeating work) tracks how many tiles from trays `1` and `2` are spent, plus the last router and its current streak length of `1` or `2`. Because `usedTwo` equals `roomIndex - usedZero - usedOne`, every step needs only two count indices instead of three.

A brute-force search tries every distinct rearrangement, which explodes as `n!` for `n = 50`. Count-based dynamic programming merges all prefixes with identical counts and ending streak into one entry, costing at most three transitions per entry.

One quick feasibility rule catches impossible strings before the loop starts.

## Why It Works

1. Any rearrangement with fixed router counts splits into disjoint swap cycles, so every valid permutation is reachable by swapping rooms.
2. Let `maxRouterCount` be the largest router count and `otherCount = n - maxRouterCount`. The `otherCount` remaining rooms create `otherCount + 1` gaps, and each gap holds at most two copies of the majority router. Therefore a valid layout exists if and only if `maxRouterCount <= 2 * (otherCount + 1)`.
3. After placing `roomIndex` rooms, valid next choices depend only on the remaining router counts, `lastRouter`, and `runIndex` (`0` for a run of `1`, `1` for a run of `2`). Keeping only the maximum score per state preserves optimality.
4. For any nonnegative counts `countZero + countOne <= 50`, the product `(countZero + 1) * (countOne + 1)` never exceeds `26 * 26 = 676`. With `6` `(lastRouter, runIndex)` pairs per count pair, a flat array of `4056` integers holds an entire layer.

The table below defines each term in the transition and feasibility formula.

| Term | Meaning |
|---|---|
| `maxRouterCount` | Largest count among routers `1`, `2`, and `3` |
| `otherCount` | Total count of the other two routers (`roomCount - maxRouterCount`) |
| `usedZero`, `usedOne` | Rooms already assigned to routers `1` and `2` |
| `usedTwo` | Derived count for router `3` (`roomIndex - usedZero - usedOne`) |
| `lastRouter`, `runIndex` | Previous router (`0..2`) and streak length minus one (`0` or `1`) |
| `matchGain` | `1` when the placed router equals `rooms[roomIndex]`, else `0` |

These six values uniquely identify every legal prefix transition.

### Worked Example

Consider the second sample string `11111111322` (`roomCount = 11`). Its counts are `countZero = 8`, `countOne = 2`, and `countTwo = 1`.

Here `maxRouterCount = 8` and `otherCount = 3`. The bound `2 * (3 + 1) = 8` holds with equality, so the eight `1`s must form four pairs separated by the three remaining rooms.

Placing router `3` at index `8` keeps that room unchanged while routers `2` fill the other two gaps at indices `2` and `5`. The table below shows every room in the optimal layout `11211211311`.

| Index | Original | New | Kept |
|---|---|---|---|
| 0 | `1` | `1` | `1` |
| 1 | `1` | `1` | `1` |
| 2 | `1` | `2` | `0` |
| 3 | `1` | `1` | `1` |
| 4 | `1` | `1` | `1` |
| 5 | `1` | `2` | `0` |
| 6 | `1` | `1` | `1` |
| 7 | `1` | `1` | `1` |
| 8 | `3` | `3` | `1` |
| 9 | `2` | `1` | `0` |
| 10 | `2` | `1` | `0` |

Seven positions match (`0, 1, 3, 4, 6, 7, 8`), matching the sample output `7`.

## Code

### Constants and Buffers

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstRouterValue = 49
  routerKinds = 3
  maxRunAllowed = 2
  statesPerCount = routerKinds * maxRunAllowed
  maxRooms = 50
  maxCountPairs = ((maxRooms + 2) div 2) * ((maxRooms + 2) div 2)
  maxTableSlots = maxCountPairs * statesPerCount
  unreachableScore = -1
```

This block fixes the table size and I/O constants at compile time. `maxCountPairs` equals `26 * 26 = 676`, bounding every legal count pair for `maxRooms = 50`. Using `unreachableScore = -1` separates unvisited states from a valid score of `0`.

### Fast Input and Buffered Output

```nim
proc readRoomString(roomCount: var int; routerTotals: var array[routerKinds, int]): bool =
  skipWhitespace()
  if scanPos >= inputLength:
    return false
  roomCount = 0
  routerTotals[0] = 0
  routerTotals[1] = 0
  routerTotals[2] = 0
  while scanPos < inputLength and ord(inputData[scanPos]) > 32:
    let routerIndex = ord(inputData[scanPos]) - firstRouterValue
    if routerIndex >= 0 and routerIndex < routerKinds and roomCount < maxRooms:
      rooms[roomCount] = routerIndex
      inc routerTotals[routerIndex]
      inc roomCount
    inc scanPos
  return true
```

This scanner parses each token in place from `inputData` without allocating temporary strings. Skipping bytes `<= 32` handles blank lines, tabs, trailing spaces, and CRLF endings. It maps `'1'..'3'` directly to `0..2` and counts totals in one linear pass.

### Feasibility Check and Base Layer

```nim
  if roomCount == 0:
    return 0
  let countZero = routerTotals[0]
  let countOne = routerTotals[1]
  let countTwo = routerTotals[2]
  let maxRouterCount = max(countZero, max(countOne, countTwo))
  let otherCount = roomCount - maxRouterCount
  if maxRouterCount > maxRunAllowed * (otherCount + 1):
    return -1
  if roomCount <= maxRunAllowed:
    return roomCount

  let secondStride = countOne + 1
  var currentLayer = 0
  var nextLayer = 1

  clearLayer(currentLayer, 1, routerTotals, secondStride)
  for startRouter in 0..<routerKinds:
    if routerTotals[startRouter] > 0:
      let usedZero = if startRouter == 0: 1 else: 0
      let usedOne = if startRouter == 1: 1 else: 0
      let stateOffset = startRouter * maxRunAllowed
      let matchGain = if startRouter == rooms[0]: 1 else: 0
      dpTables[currentLayer][(usedZero * secondStride + usedOne) * statesPerCount + stateOffset] = matchGain
```

This setup rejects impossible strings and short lengths in `O(1)` time before touching the table. It clears only the valid slots for `filledCount = 1` so stale scores from earlier test cases never leak. Each available starting router seeds `runIndex = 0` at index `0`.

### Rolling Layer Transition

```nim
  for roomIndex in 1..<roomCount:
    let nextFilled = roomIndex + 1
    clearLayer(nextLayer, nextFilled, routerTotals, secondStride)
    let originalRouter = rooms[roomIndex]
    let minUsedZero = max(0, roomIndex - countOne - countTwo)
    let maxUsedZero = min(roomIndex, countZero)
    for usedZero in minUsedZero..maxUsedZero:
      let minUsedOne = max(0, roomIndex - usedZero - countTwo)
      let maxUsedOne = min(roomIndex - usedZero, countOne)
      for usedOne in minUsedOne..maxUsedOne:
        let usedTwo = roomIndex - usedZero - usedOne
        let baseSlot = (usedZero * secondStride + usedOne) * statesPerCount
        for lastRouter in 0..<routerKinds:
          for runIndex in 0..<maxRunAllowed:
            let currentScore = dpTables[currentLayer][baseSlot + lastRouter * maxRunAllowed + runIndex]
            if currentScore == unreachableScore:
              continue
            for nextRouter in 0..<routerKinds:
              var canUse = false
              if nextRouter == 0:
                canUse = usedZero < countZero
              elif nextRouter == 1:
                canUse = usedOne < countOne
              else:
                canUse = usedTwo < countTwo
              if not canUse:
                continue
              var nextRunIndex = 0
              if nextRouter == lastRouter:
                if runIndex == maxRunAllowed - 1:
                  continue
                nextRunIndex = runIndex + 1
              let nextUsedZero = usedZero + (if nextRouter == 0: 1 else: 0)
              let nextUsedOne = usedOne + (if nextRouter == 1: 1 else: 0)
              let candidateScore = currentScore + (if nextRouter == originalRouter: 1 else: 0)
              let targetSlot = (nextUsedZero * secondStride + nextUsedOne) * statesPerCount + nextRouter * maxRunAllowed + nextRunIndex
              if candidateScore > dpTables[nextLayer][targetSlot]:
                dpTables[nextLayer][targetSlot] = candidateScore
    let previousLayer = currentLayer
    currentLayer = nextLayer
    nextLayer = previousLayer
```

The nested loops clamp `usedZero` and `usedOne` so `usedTwo` stays inside `0..countTwo` at every step. Skipping `runIndex == maxRunAllowed - 1` when `nextRouter == lastRouter` enforces the no-three-in-a-row rule. Swapping the two integer layer indices avoids copying the `4056`-slot table between steps.

## Complexity

The table below gives time and space costs per phase and overall for `T` cases of length `n` with `k = 3` router types.

| Phase | Time | Space |
|---|---|---|
| Input read and scan | `O(T * n)` | `O(T * n)` |
| Feasibility check | `O(T)` | `O(1)` |
| Rolling count DP per case | `O(countZero * countOne * countTwo * k^2 * 2)` | `O(n^2)` |
| Buffered output | `O(T)` | `O(1)` (fixed `256 KiB` block) |
| **Total** | **`O(T * n^3)`** (at most `~5508` count triples per case) | **`O(T * n + n^2)`** |

In contrast, enumerating distinct permutations costs `O(n!)` per string, which becomes intractable well before `n = 50`. For `n <= 50` and `T <= 40`, the rolling count DP fits in `L1` cache and finishes well within the time limit.
