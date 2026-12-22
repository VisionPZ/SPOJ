# JZPFOR — Formula 3D (SPOJ)

https://www.spoj.com/problems/JZPFOR/

## Problem

You receive up to 400 distinct 3D lattice points with integer coordinates.
Two points share an edge when their Euclidean distance equals 1.
Count all simple cycles of length greater than 2 modulo `1000000007`.

Every point with the same `x` coordinate forms one slice, and each slice holds at most 8 points.
Input starts with `n`, followed by `n` lines containing `x y z`.
Output prints one integer, the number of simple cycles modulo `1000000007`.

This table lists the statement bounds and judge limits.

| Item | Limit |
| --- | --- |
| Points `n` | `n <= 400`, distinct |
| Coordinates `x, y, z` | `[-10^9, 10^9]` |
| Points per `x` slice | at most `8` |
| Modulo | `1000000007` |
| Time limit | `0.100s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

The slice width cap of 8 keeps the frontier small enough for dynamic programming.

Sample input:

```
8
0 0 0
0 0 1
0 1 0
0 1 1
1 0 0
1 0 1
1 1 0
1 1 1
```

Sample output:

```
28
```

## Idea

Imagine sweeping a flat glass pane from left to right across the 3D points, tracking only loose wire ends touching the pane.
This method is broken-profile dynamic programming (plug DP) over consecutive `x` slices.
Each slice holds at most 8 points, so at most `7193` connection patterns exist inside one slice.

Trying every edge subset directly fails because a dense graph on 400 points has hundreds of edges.
By grouping points into `x` slices, edges connect either two points in one slice or matching `(y, z)` pairs across adjacent slices.
The sweep handles one edge per slice step and avoids branching across distant slices.

The key takeaway is that every simple cycle closes once inside its rightmost `x` slice.

## Why It Works

1. Sort all points by `(x, y, z)` so each distinct `x` forms a contiguous slice.
2. Any gap (`sliceX > prevSliceX + 1`) or single-point slice (`sliceWidth < 2`) blocks every cycle from crossing.
3. Inside a slice, each point is `unusedMark` (degree 0), `closedMark` (degree 2), or paired with another point (degree 1).
4. In 3D space, open pairs can cross, so the state records arbitrary partial matchings rather than planar brackets.
5. Crossing from slice `x - 1` to slice `x` is forced: every paired point must step to its matching `(y, z)` neighbor, or the state drops.
6. After crossing, both `unusedMark` and `closedMark` become `unusedMark` in slice `x`, because neither took the `x`-direction edge.
7. Adding an in-slice edge `(firstSlot, secondSlot)` merges two endpoints, extends one endpoint, creates a pair, or closes a cycle.
8. Closing a pair counts as a valid simple cycle only when `activePlugs == 2`, preventing disconnected multi-cycle unions.

This table defines every state mark and transition case for one edge `(firstSlot, secondSlot)`.

| First point | Second point | Result when taking the edge |
| --- | --- | --- |
| `closedMark` | any | invalid (would create degree 3) |
| `unusedMark` | `unusedMark` | pair `firstSlot` with `secondSlot` |
| `unusedMark` | paired with `partnerSlot` | mark `secondSlot` closed, pair `firstSlot` with `partnerSlot` |
| paired with `partnerSlot` | `unusedMark` | mark `firstSlot` closed, pair `secondSlot` with `partnerSlot` |
| paired with `secondSlot` | paired with `firstSlot` | add ways to `totalCycles` if `activePlugs == 2` |
| paired with `firstPartner` | paired with `secondPartner` | mark both closed, pair `firstPartner` with `secondPartner` |

These rules ensure every vertex in a finished cycle reaches degree 2 with no extra components.

Worked example on the sample unit cube `[0, 1]^3`:
Label the four `(y, z)` points in each slice as `0=(0,0)`, `1=(0,1)`, `2=(1,0)`, `3=(1,1)`.
Slice `x = 0` has 4 edges: `(0,1)`, `(0,2)`, `(1,3)`, and `(2,3)`.

- Processing slice `x = 0` closes `1` cycle immediately (the back face) and leaves `9` collapsed pairing patterns.
- Empty pairing `[]` survives in `1` way and closes `1` cycle on slice `x = 1` (`1 * 1 = 1`).
- Four adjacent pairs `(0,1)`, `(0,2)`, `(1,3)`, `(2,3)` each survive in `2` ways and close in `2` ways (`4 * 2 * 2 = 16`).
- Two diagonal pairs `(0,3)`, `(1,2)` each survive in `2` ways and close in `2` ways (`2 * 2 * 2 = 8`).
- Two double pairs `(0,1)+(2,3)` and `(0,2)+(1,3)` each survive in `1` way and close in `1` way (`2 * 1 * 1 = 2`).
- Total cycles equal `1 + 1 + 16 + 8 + 2 = 28`.

Because the 3D lattice is bipartite, no cycle of length 2 or odd length exists.
Every closed path uses at least 4 distinct vertices and 4 distinct edges.
All additions wrap modulo `1000000007` using subtraction instead of division.

## Code

This block generates all valid states for one slice width `width` (`2..8`) and indexes them in an open-addressing hash table.
Packing each slot into 4 bits fits all 8 slots into one `uint32` key with zero collisions.
The recursive builder visits at most `7193` states when `width = 8`.

```nim
proc generateStates(slotIdx: int, width: int) =
  if slotIdx == width:
    let newId = genSpace[].count
    genSpace[].states.add workState
    insertState(genSpace[], workState, newId)
    genSpace[].count.inc
    return
  if workState[slotIdx] != -1'i8:
    generateStates(slotIdx + 1, width)
    return
  workState[slotIdx] = unusedMark
  generateStates(slotIdx + 1, width)
  workState[slotIdx] = closedMark
  generateStates(slotIdx + 1, width)
  for partnerIdx in (slotIdx + 1) ..< width:
    if workState[partnerIdx] == -1'i8:
      workState[slotIdx] = int8(partnerIdx)
      workState[partnerIdx] = int8(slotIdx)
      generateStates(slotIdx + 1, width)
      workState[partnerIdx] = -1'i8
  workState[slotIdx] = -1'i8
```

This block lazily builds the edge transition table for one pair `(firstSlot, secondSlot)` inside a slice.
It stores `invalidTransition` (`-1`), `cycleCloseTransition` (`-2`), or the next state index in an `int16` array.
Each edge checks `activePlugs == 2` before returning `cycleCloseTransition`, preventing disconnected cycles.

```nim
proc ensureEdgeTransition(width: int, firstSlot: int, secondSlot: int): int =
  let edgeKey = firstSlot * maxSliceWidth + secondSlot
  if spaces[width].edgeBuilt[edgeKey]:
    return edgeKey
  spaces[width].edgeBuilt[edgeKey] = true
  let totalStates = spaces[width].count
  var table = newSeq[int16](totalStates)
  for stateId in 0 ..< totalStates:
    let baseStatus = spaces[width].states[stateId]
    let firstMark = baseStatus[firstSlot]
    let secondMark = baseStatus[secondSlot]
    if firstMark == closedMark or secondMark == closedMark:
      table[stateId] = invalidTransition
    elif firstMark == unusedMark and secondMark == unusedMark:
      var nextStatus = baseStatus
      nextStatus[firstSlot] = int8(secondSlot)
      nextStatus[secondSlot] = int8(firstSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif firstMark == unusedMark:
      var nextStatus = baseStatus
      let partnerSlot = int(secondMark)
      nextStatus[secondSlot] = closedMark
      nextStatus[firstSlot] = int8(partnerSlot)
      nextStatus[partnerSlot] = int8(firstSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif secondMark == unusedMark:
      var nextStatus = baseStatus
      let partnerSlot = int(firstMark)
      nextStatus[firstSlot] = closedMark
      nextStatus[secondSlot] = int8(partnerSlot)
      nextStatus[partnerSlot] = int8(secondSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif int(firstMark) == secondSlot:
      var activePlugs = 0
      for slotIdx in 0 ..< width:
        if baseStatus[slotIdx] < unusedMark:
          activePlugs.inc
      if activePlugs == 2:
        table[stateId] = cycleCloseTransition
      else:
        table[stateId] = invalidTransition
    else:
      var nextStatus = baseStatus
      let firstPartner = int(firstMark)
      let secondPartner = int(secondMark)
      nextStatus[firstSlot] = closedMark
      nextStatus[secondSlot] = closedMark
      nextStatus[firstPartner] = int8(secondPartner)
      nextStatus[secondPartner] = int8(firstPartner)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
  spaces[width].transitions[edgeKey] = table
  return edgeKey
```

This block carries surviving states across one consecutive `x` step by remapping matched `(y, z)` slots.
If any open plug lacks a neighbor in the new slice, the state drops immediately.
Because `prevMark >= unusedMark` maps to `unusedMark`, old closed vertices become free to start new edges in the next slice.

```nim
        for prevStateId in 0 ..< prevStateCount:
          let ways = curDp[prevStateId]
          if ways == 0'u32:
            continue
          let prevStatus = spaces[prevWidth].states[prevStateId]
          var canCarry = true
          for prevSlot in 0 ..< prevWidth:
            if prevStatus[prevSlot] < unusedMark and matchNext[prevSlot] == -1:
              canCarry = false
              break
          if not canCarry:
            continue
          var carriedStatus: StateTuple
          for curSlot in 0 ..< sliceWidth:
            let prevSlot = matchPrev[curSlot]
            if prevSlot == -1:
              carriedStatus[curSlot] = unusedMark
            else:
              let prevMark = prevStatus[prevSlot]
              if prevMark >= unusedMark:
                carriedStatus[curSlot] = unusedMark
              else:
                carriedStatus[curSlot] = int8(matchNext[int(prevMark)])
          let nextStateId = lookupState(spaces[sliceWidth], carriedStatus)
          addMod(carryDp[nextStateId], ways)
      swap(curDp, carryDp)
```

This block relaxes every unit-distance edge inside the current slice using the cached transition table.
Copying `curDp` into `nextDp` keeps the skip-edge branch in bulk memory order.
Non-zero entries then apply the take-edge transition in constant time using `addMod`.

```nim
    for firstSlot in 0 ..< sliceWidth:
      let firstPoint = points[sliceStart + firstSlot]
      for secondSlot in (firstSlot + 1) ..< sliceWidth:
        let secondPoint = points[sliceStart + secondSlot]
        let deltaY = abs(firstPoint.coordY - secondPoint.coordY)
        let deltaZ = abs(firstPoint.coordZ - secondPoint.coordZ)
        if deltaY + deltaZ != 1:
          continue
        let edgeKey = ensureEdgeTransition(sliceWidth, firstSlot, secondSlot)
        copyMem(addr nextDp[0], addr curDp[0], curStateCount * sizeof(uint32))
        for stateId in 0 ..< curStateCount:
          let ways = curDp[stateId]
          if ways == 0'u32:
            continue
          let targetId = int(spaces[sliceWidth].transitions[edgeKey][stateId])
          if targetId >= 0:
            addMod(nextDp[targetId], ways)
          elif targetId == int(cycleCloseTransition):
            addMod(totalCycles, ways)
        swap(curDp, nextDp)
```

This helper reads stdin once, scans signed 64-bit integers without splitting strings, and adds modulo `1000000007` without division.
Avoiding `%` keeps the inner transition loop down to an add, compare, and conditional subtract.

```nim
proc addMod(target: var uint32, delta: uint32) {.inline.} =
  var summed = target + delta
  if summed >= moduloValue:
    summed -= moduloValue
  target = summed
```

## Complexity

Let `n <= 400` be the point count, `k <= 8` be the maximum slice width, and `S(k)` be the state count (`S(8) = 7193`).
At most `n / k` slices of width `k` exist, and an 8-point 2D grid slice contains at most `10` unit edges.

This table breaks down time and space across all phases.

| Phase | Time | Space |
| --- | --- | --- |
| Read and sort points | `O(n^2)` | `O(n)` |
| Build state tables (`k <= 8`) | `O(S(k) * k)` | `O(S(k))` |
| Build edge transition tables | `O(E_used * S(k))` | `O(E_used * S(k))` |
| Slice crossings and edge DP | `O(E_total * S(k))` | `O(S(k))` |
| Total | `O(n^2 + E_total * S(k))` | `O(n + E_used * S(k))` |

With `E_total <= 500`, `E_used <= 28`, and `S(8) = 7193`, the DP executes at most `3.6 * 10^6` steps.
All tables fit in under 1 MB of memory.
By contrast, backtracking all simple cycles directly takes exponential time in `n`.
The sweep reduces a 3D global cycle problem to small flat-array transitions across slices.
