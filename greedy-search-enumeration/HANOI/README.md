# HANOI — Nightmare in the Towers of Hanoi (SPOJ)

https://www.spoj.com/problems/HANOI/

## Problem

Each test case gives `n` towers in a line and `m` disks of sizes `1` through `m` stacked on some towers.
Move all disks to target tower `k` in as few valid moves as possible.

A move shifts one top disk from tower `a` to tower `b` with `|a - b| <= d`.
No larger disk may land on a smaller disk.
Every input instance has a valid solution of at most `20000` moves.

Input starts with `t`, the number of test cases.
Each test case gives `n`, `k`, `m`, and `d`, followed by `m` pairs `(tower, disk)`.
Output prints the 1-based case index, a list of `a b` move lines, and a terminating `0 0` line.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | `t <= 1000` |
| Towers `n` | `3 <= n <= 100` |
| Target tower `k` | `1 <= k <= n` |
| Disks `m` | `m <= 100` |
| Max distance `d` | `1 <= d <= n - 1` |
| Output cap | `30000 kB` |
| Time limit | `17000 ms` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Every case uses valid starting stacks where smaller disks rest on larger disks.

Sample input:

```
5
3 3 3 2
1 1
1 2
1 3
3 1 3 2
1 1
1 2
1 3
4 4 4 2
1 1
1 2
1 3
1 4
4 4 4 2
1 1
1 2
2 4
4 3
4 4 4 3
1 1
4 2
4 3
4 4
```

Sample output:

```
1
1 3
1 2
3 2
1 3
2 1
2 3
1 3
0 0
2
0 0
3
0 0
4
4 3
2 4
3 4
1 2
1 3
3 4
2 4
0 0
5
1 2
0 0
```

## Idea

Split the disks into a smaller top group and a larger bottom group, like clearing boxes off a workbench to move a heavy crate underneath.
Precompute split tables for complete graphs (Frame-Stewart) and path graphs (two-leg endpoint splitting), then pick the shortest valid sequence from a small portfolio of strategies.

For three towers, exact recursion gives the minimum move count for both `d = 1` and `d = 2`.
For tiny distance-restricted cases with at most `4096` states, breadth-first search (BFS) finds the exact shortest path.
For larger cases, generalized Frame-Stewart pairs with fan-out parking and a direct greedy clearer.
This beats moving one disk at a time over fixed pegs in both move count and speed.

Every candidate runs through a live tower simulator with rollback, so every emitted move stays legal.

## Why It Works

1. Any disk already at the bottom of target tower `k` with no smaller disk below it never needs to move.
2. On a line graph with step limit `d`, greedy farthest-hop walking finds the exact shortest clear path for a single disk.
3. A subset of towers stays connected if and only if consecutive sorted tower indices differ by at most `d`.
4. Smaller disks treat larger disks as walkable floor, so smaller groups can cross over parked larger disks.
5. Removing an auxiliary tower `aux` that holds no disk above `splitDisk` lets the large group move independently on the reduced tower set.
6. When every valid removable tower holds some large disk, burying the prefix below the smallest blocking maximum disk `fallbackMax` keeps the remaining upper disks free.
7. When both endpoints hold the largest disk and the target, use a five-step two-leg split. Move the small prefix to `target`, shift the large group to `midPeg`, evacuate the prefix to `evPeg`, finish the large group, and restore the prefix.
8. When enough free towers exist around a single hop, fanning out the small disks farthest-first avoids recursive stacking.
9. The lower bound sums `ceil(|initPeg[disk] - targetTower| / maxDist)` across misplaced disks, stopping extra candidates immediately when matched.

The table below defines each term in the program.

| Term | Meaning |
| --- | --- |
| `PegMask` | Two 64-bit bitmasks representing active towers `1..100` |
| `fsCost`, `fsSplit` | Frame-Stewart dynamic programming cost and split count |
| `lineCost`, `lineSplit` | Two-leg path-graph cost and split count |
| `lineAdjCost` | Estimated cost for adjacent-tower transfers on a path |
| `activeHigh` | Largest disk not yet fixed at the bottom of `targetTower` |
| `lowerBound` | Sum of shortest single-disk hop counts to `targetTower` |
| `bfsStateCap` | Maximum state count (`4096`) allowed for exact small-state BFS |
| `flushBlockBytes` | Output flush threshold (`262144` bytes) |

All tower sets and disk states live in flat fixed-size arrays with zero dynamic hashing.

The script-generated trace below solves sample case 4 (`n = 4, k = 4, m = 4, d = 2`) in `7` moves.

| Step | Move | Tower 1 | Tower 2 | Tower 3 | Tower 4 |
| --- | --- | --- | --- | --- | --- |
| 0 | start | 2 1 | 4 | - | 3 |
| 1 | `4 -> 3` (disk 3) | 2 1 | 4 | 3 | - |
| 2 | `2 -> 4` (disk 4) | 2 1 | - | 3 | 4 |
| 3 | `3 -> 4` (disk 3) | 2 1 | - | - | 4 3 |
| 4 | `1 -> 3` (disk 1) | 2 | - | 1 | 4 3 |
| 5 | `1 -> 2` (disk 2) | - | 2 | 1 | 4 3 |
| 6 | `2 -> 4` (disk 2) | - | - | 1 | 4 3 2 |
| 7 | `3 -> 4` (disk 1) | - | - | - | 4 3 2 1 |

Every move keeps distance at most `2` and ends with `[4, 3, 2, 1]` stacked on tower `4`.

## Code

Compiler pragmas and fixed limits:

```nim
{.push checks: off.}
{.passC: "-O3".}

const maxTowers = 100
const maxDisks = 100
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const infCost = 1_000_000_000_000_000'i64
const candidateMoveCap = 2_000_000
const bfsStateCap = 4096
```

This disables runtime checks for speed and pins all table bounds to the statement limits.
`flushBlockBytes` keeps memory bounded while writing large move streams in blocks.

Bitmask connectivity check on sorted tower indices:

```nim
proc isMaskConnected(mask: PegMask, towerCount: int, maxDist: int): bool =
  var prevPeg = 0
  for peg in 1..towerCount:
    if hasPeg(mask, peg):
      if prevPeg != 0 and peg - prevPeg > maxDist:
        return false
      prevPeg = peg
  true
```

A linear scan replaces graph traversal because edges connect towers within distance `maxDist`.
Any gap larger than `maxDist` splits the active tower set into disconnected components.

Exact shortest clear path walk using greedy farthest hops:

```nim
proc walkDiskInMask(state: var SolverState, disk: int, dst: int, allowed: PegMask): bool =
  if state.aborted:
    return false
  var curPeg = state.diskPeg[disk]
  if curPeg == dst:
    return true
  if topDisk(state, curPeg) != disk:
    return false
  var pathBuf: array[maxTowers + 1, int]
  var pathLen = 0
  let stepLimit = state.maxDist
  while curPeg != dst:
    var chosen = 0
    if curPeg < dst:
      let upper = if curPeg + stepLimit < dst: curPeg + stepLimit else: dst
      var nxt = upper
      while nxt > curPeg:
        if hasPeg(allowed, nxt) and topDisk(state, nxt) > disk:
          chosen = nxt
          break
        dec nxt
    else:
      let lower = if curPeg - stepLimit > dst: curPeg - stepLimit else: dst
      var nxt = lower
      while nxt < curPeg:
        if hasPeg(allowed, nxt) and topDisk(state, nxt) > disk:
          chosen = nxt
          break
        inc nxt
    if chosen == 0:
      return false
    pathBuf[pathLen] = chosen
    inc pathLen
    curPeg = chosen
  var prevPeg = state.diskPeg[disk]
  for i in 0..pathLen - 1:
    if not recordMove(state, prevPeg, pathBuf[i]):
      return false
    prevPeg = pathBuf[i]
  true
```

Taking the farthest legal step never lengthens a path in an interval graph.
If no tower inside the next `stepLimit` positions has a larger top disk, no clear path exists.

Exact recursive solver for three towers (`d = 1` and `d = 2`):

```nim
proc moveThreePegs(
    state: var SolverState,
    lowDisk: int,
    highDisk: int,
    target: int,
    pegA: int,
    pegB: int,
    pegC: int
) =
  var curHigh = highDisk
  while curHigh >= lowDisk and state.diskPeg[curHigh] == target:
    dec curHigh
  if curHigh < lowDisk or state.aborted:
    return
  let src = state.diskPeg[curHigh]
  let other = pegA + pegB + pegC - src - target
  let dist = if src > target: src - target else: target - src
  if dist <= state.maxDist:
    moveThreePegs(state, lowDisk, curHigh - 1, other, pegA, pegB, pegC)
    discard recordMove(state, src, target)
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)
  else:
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)
    discard recordMove(state, src, pegB)
    moveThreePegs(state, lowDisk, curHigh - 1, src, pegA, pegB, pegC)
    discard recordMove(state, pegB, target)
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)
```

When `src` and `target` are directly connected, the standard three-step recursion moves `curHigh` once.
When `src` and `target` sit at opposite ends with `d = 1`, `curHigh` crosses through middle tower `pegB` in five steps.

Exact rollback helper for speculative fan-out attempts:

```nim
proc rollbackTo(state: var SolverState, savedLen: int) =
  var idx = state.moves.len - 1
  while idx >= savedLen:
    let packed = int(state.moves[idx])
    let src = packed shr 8
    let dst = packed and 255
    let dstLen = state.towerLen[dst] - 1
    let movedDisk = state.towerDisks[dst][dstLen]
    state.towerLen[dst] = dstLen
    let srcLen = state.towerLen[src]
    state.towerDisks[src][srcLen] = movedDisk
    state.towerLen[src] = srcLen + 1
    state.diskPeg[movedDisk] = src
    dec idx
  state.moves.setLen(savedLen)
  state.aborted = false
```

Reversing moves in place avoids copying the 80 KB `SolverState` array onto the call stack.
Stack memory stays constant regardless of recursion depth.

Strategy dispatch inside `solveCase`:

```nim
  if towerCount == 3:
    initState(workState, towerCount, targetTower, diskCount, maxDist, initPegs, candidateMoveCap)
    moveThreePegs(workState, 1, activeHigh, targetTower, 1, 2, 3)
    if not workState.aborted:
      bestMoves = workState.moves
      haveBest = true
  elif maxDist < towerCount - 1 and trySmallBfs(towerCount, targetTower, activeHigh, maxDist, initPegs, bestMoves):
    haveBest = true
  else:
    var limitNow = candidateMoveCap
    initState(workState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
    solveRange(workState, 1, activeHigh, targetTower, allPegs, towerCount, 0, true, 0)
    if not workState.aborted:
      bestMoves = workState.moves
      haveBest = true
      limitNow = bestMoves.len

    let skipRedundant = (maxDist >= towerCount - 1 and singleStack and haveBest)

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound) and activeHigh <= 40:
      initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
      if tryGreedyDirect(altState, activeHigh, targetTower, allPegs) and not altState.aborted:
        bestMoves = altState.moves
        haveBest = true
        limitNow = bestMoves.len

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound):
      initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
      solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, 0, false, 0)
      if not altState.aborted:
        bestMoves = altState.moves
        haveBest = true
        limitNow = bestMoves.len

    if (not skipRedundant) and maxDist < towerCount - 1:
      for mode in [1, 2, 3]:
        if haveBest and bestMoves.len <= lowerBound:
          break
        initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
        solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, 0, false, mode)
        if not altState.aborted:
          bestMoves = altState.moves
          haveBest = true
          limitNow = bestMoves.len

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound) and (activeHigh <= 60 or maxDist < towerCount - 1):
      for bias in [-2, -1, 1, 2]:
        if haveBest and bestMoves.len <= lowerBound:
          break
        initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
        solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, bias, true, 0)
        if not altState.aborted:
          bestMoves = altState.moves
          haveBest = true
          limitNow = bestMoves.len
```

Each competing candidate aborts the moment its move count reaches `limitNow`.
Single-stack clique instances skip redundant passes because Frame-Stewart already hits its best split.

Buffered input scanner and block output writer:

```nim
proc readAllInput() =
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  scanPos = 0

proc scanInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Reading stdin once avoids per-token allocations and skips blank lines, tabs, and CRLF endings.
Writing in 256 KiB chunks keeps output syscall overhead tiny even for millions of moves.

## Complexity

The table below lists time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Table precomputation | `O(N * M^2)` once | `O(N * M)` |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Small-state BFS | `O(n^m * n * d)` capped at `4096` states | `O(4096)` |
| Recursive solver per candidate | `O(moves * n)` worst case | `O(m + moves)` |
| Output write | `O(output bytes)` | `O(256 KiB)` buffer |

With `N = 100` and `M = 100`, precomputation takes about one million integer ops total.
Total runtime per test case scales linearly with the emitted move count times a small tower-selection scan.
A naive three-peg solver ignores extra towers and produces `2^m` or `3^m` moves, exceeding both the move budget and output limit.

The multi-strategy portfolio keeps move counts low across cliques, path graphs, and scattered states while staying far under the judge limit.
