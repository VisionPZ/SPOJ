# MSWP — Minesweeper (SPOJ)

https://www.spoj.com/problems/MSWP/

## Problem

Each input board is a partial Minesweeper grid with numbered clues and unknown cells. Place the exact required number of mines on unknown cells to satisfy every clue.

The first integer `t` gives the number of test cases. Each case starts with integers `H`, `W`, and `N` for height, width, and total mines. Then `H` rows of `W` characters follow, using digits `1` to `8` for revealed counts and `.` for unknown cells.

For each case, output `Y` followed by the `H` by `W` grid, or output `N` to skip the case. Replace `N` unknown `.` cells with `X` and keep all clue digits unchanged. Let `C` be satisfied clues and `I` be violated clues; the case scores `max(0, C - I)`, or `10 * C` when `I` equals zero.

The table below summarizes the stated input bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `t` | `t <= 500` |
| Grid size `H, W` | `5 <= H, W <= 50` |
| Mine count `N` | `1 <= N <= H * W` |
| Time limit | `30 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample keeps two boards in one stream, and the example output skips solving the second board accurately.

Sample input:

```text
2
8 8 19
........
2323..2.
..23...2
.3..33..
2.321...
....1.32
.3...3..
1...2..2
6 6 6
111.1.
1.2121
112.21
..112.
122111
1..1..
```

Sample output:

```text
Y
X.X.....
2323X.2X
.X23XX.2
X3X.33.X
2.321X.X
.XX.1.32
.3...3X.
1X.X2XX2
Y
111X1.
1X2121
112X21
..112.
122111
1.X1XX
```

## Idea

The solver works like crossing forced squares off a paper grid before guessing. First, it applies single-clue rules, pairwise clue subtraction, and failed-literal probing (testing both choices for a cell). Next, it splits remaining frontier cells into connected components, searches each component with deterministic restarts, and combines counts with subset-sum DP (dynamic programming).

When search hits its deterministic budget, a min-conflicts local search repairs violations while keeping exact mine count `N`. A shared budget pool moves unused work from easy boards to harder boards, keeping runtime predictable. Naive brute force over all `2^(H * W)` assignments explodes even on a `5x5` grid.

That layered pipeline captures the tenfold perfect-solve bonus whenever exact search or repair hits zero violations.

## Why It Works

1. Every numbered cell enforces one exact count over its unknown neighbors, so zero remaining mines forces all safe and full remaining count forces all mines.
2. For two overlapping clues `A` and `B`, subtracting counts isolates cells unique to `A` and `B`, forcing both sets whenever the difference hits either extreme.
3. Probing assigns a frontier cell to mine and safe; a contradiction forces the opposite value, and identical forced cells in both branches always hold.
4. Frontier cells with no shared clue constraints split into independent components linked only by the global mine total.
5. Interior cells touch no clue at all, so any `freeCount` interior cells widen the valid frontier mine sum to `[N - freeCount, N]`.
6. Subset-sum DP joins per-component witness counts to hit that exact interval, and exact-`N` swaps guarantee legal output on every `Y` board.

The table below lists each term used in the propagation and component rules.

| Term | Meaning |
| --- | --- |
| `remNeed[c]` | Remaining mines required around clue `c` |
| `remUnk[c]` | Undecided unknown neighbors around clue `c` |
| `diff` | `remNeed[A] - remNeed[B]` for two overlapping clues |
| `onlyA`, `onlyB` | Undecided neighbors belonging solely to `A` or solely to `B` |
| `targetLo`, `targetHi` | Legal total mine interval for remaining frontier cells |

Every term matches the flat arrays inside the solver loop.

A script trace on the second sample board (`6x6`, `N = 6`) shows single-clue propagation alone finishing all 11 unknown cells in one round:

```text
Round 1: 11 forced
  (0, 0, '1', (1, 1), 'mine')
  (0, 2, '1', (0, 3), 'safe')
  (0, 4, '1', (0, 5), 'mine')
  (1, 2, '2', (2, 3), 'mine')
  (2, 0, '1', (3, 0), 'safe')
  (2, 0, '1', (3, 1), 'safe')
  ... (5 more)
After Rule A: mines=6, unknown=[]
```

The second sample board yields all 25 clues satisfied with zero violations for score `250`.

## Code

Bulk input and hand integer scanner:

```nim
proc readAllInput() =
  inputData = newString(0)
  var chunkBuffer = newString(chunkReadBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], chunkReadBytes)
    if bytesRead <= 0: break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunkBuffer[0], bytesRead)
  scanPos = 0

proc flushOutput(forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc readNextInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc(scanPos)
  result = value
```

`readAllInput` reads stdin in `64 KiB` chunks into `inputData`, handling CRLF and missing final newlines cleanly. `readNextInt` skips non-digit separators and parses integers without allocating tokens, costing `O(input bytes)`. `flushOutput` batches writes in `256 KiB` blocks so large outputs avoid per-line stream overhead.

Trail-based assignment and rollback:

```nim
proc assignDot(dotIdx: int, val: int8, qHead: var int, qTail: var int): bool =
  let cur = dotState[dotIdx]
  if cur != stateUnknown: return cur == val
  dotState[dotIdx] = val
  trail[trailTop] = dotIdx
  inc(trailTop)
  if val == stateMine: inc(currentMines) else: inc(currentSafe)
  let eStart = dotClueStart[dotIdx]
  for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
    let clueIdx = dotClues[eIdx]
    dec(clueRemUnk[clueIdx])
    if val == stateMine: dec(clueRemNeed[clueIdx])
    if clueRemNeed[clueIdx] < 0 or clueRemNeed[clueIdx] > clueRemUnk[clueIdx]:
      return false
    if inDirtyQueue[clueIdx] != dirtyStamp:
      inDirtyQueue[clueIdx] = dirtyStamp
      dirtyQueue[qTail] = clueIdx
      inc(qTail)
  result = true

proc undoTrail(savedTop: int) =
  while trailTop > savedTop:
    dec(trailTop)
    let dotIdx = trail[trailTop]
    let val = dotState[dotIdx]
    dotState[dotIdx] = stateUnknown
    if val == stateMine: dec(currentMines) else: dec(currentSafe)
    let eStart = dotClueStart[dotIdx]
    for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
      let clueIdx = dotClues[eIdx]
      inc(clueRemUnk[clueIdx])
      if val == stateMine: inc(clueRemNeed[clueIdx])
```

`assignDot` records each decision on `trail` and updates at most 8 neighboring clues in `O(1)` time. An immediate range check catches contradictions before the queue finishes, avoiding wasted search. `undoTrail` restores `dotState` and clue counts in exact reverse order with zero heap allocation.

Tightest-clue branching heuristic:

```nim
proc pickBranchDot(branchVal: var int8): int =
  var bestClue = -1
  var bestUnk = 100000
  var bestSlack = 100000
  for pos in 0 ..< dfsActiveClueLen:
    let clueIdx = dfsActiveClues[pos]
    let unkCount = clueRemUnk[clueIdx]
    if unkCount > 0:
      let needMines = clueRemNeed[clueIdx]
      let slack = min(needMines, unkCount - needMines)
      if unkCount < bestUnk or (unkCount == bestUnk and slack < bestSlack):
        bestUnk = unkCount
        bestSlack = slack
        bestClue = clueIdx
  if bestClue == -1:
    for pos in 0 ..< dfsActiveLen:
      let dotIdx = dfsActiveDots[pos]
      if dotState[dotIdx] == stateUnknown:
        branchVal = if dfsMode == modeMaxMines: stateMine else: stateSafe
        return dotIdx
    return -1
  var bestDot = -1
  var bestDeg = -1
  var bestHash = 0'u64
  let eStart = clueDotStart[bestClue]
  for eIdx in eStart ..< eStart + clueDotLen[bestClue]:
    let dotIdx = clueDots[eIdx]
    if dotState[dotIdx] == stateUnknown:
      let deg = activeDegreeOf(dotIdx)
      let tieHash = if dfsRestartBias > 0: nextRandom() else: uint64(dotIdx)
      if deg > bestDeg or (deg == bestDeg and tieHash < bestHash):
        bestDeg = deg
        bestHash = tieHash
        bestDot = dotIdx
  if dfsMode == modeMinMines: branchVal = stateSafe
  elif dfsMode == modeMaxMines: branchVal = stateMine
  else:
    branchVal = if clueRemNeed[bestClue] * 2 >= clueRemUnk[bestClue]: stateMine else: stateSafe
    if (dfsRestartBias and 1) == 1: branchVal = 1'i8 - branchVal
  result = bestDot
```

`pickBranchDot` selects the active clue with fewest undecided neighbors, breaking ties by smallest slack. Inside that clue, it picks the unknown cell touching the most active clues to trigger rapid propagation cascades. Restarts switch value bias and deterministic tie hashes to escape stalled subtrees.

Subset-sum DP across independent components:

```nim
proc runSubsetDp(compDotLists: seq[seq[int]], allCountsList: seq[seq[int]], allAssignList: seq[seq[seq[int8]]], targetLo: int, targetHi: int): bool =
  let compCount = compDotLists.len
  let stride = min(dotCount, targetHi) + 1
  var reach = newSeq[int8](stride)
  var nextReach = newSeq[int8](stride)
  var prevSum = newSeq[int]((compCount + 1) * stride)
  var choice = newSeq[int]((compCount + 1) * stride)
  reach[0] = 1
  var runMax = 0
  for compIdx in 0 ..< compCount:
    let rowOff = (compIdx + 1) * stride
    for s in 0 .. runMax: nextReach[s] = 0
    var newMax = runMax
    let counts = allCountsList[compIdx]
    for s in 0 .. runMax:
      if reach[s] != 0:
        for chIdx in 0 ..< counts.len:
          let nextSum = s + counts[chIdx]
          if nextSum < stride and nextReach[nextSum] == 0:
            nextReach[nextSum] = 1
            prevSum[rowOff + nextSum] = s
            choice[rowOff + nextSum] = chIdx
            if nextSum > newMax: newMax = nextSum
    for s in 0 .. newMax:
      reach[s] = nextReach[s]
      nextReach[s] = 0
    runMax = newMax
  var chosenTotal = -1
  for scanSum in targetLo .. min(targetHi, stride - 1):
    if reach[scanSum] != 0:
      chosenTotal = scanSum
      break
  if chosenTotal == -1: return false
  var curSum = chosenTotal
  var compIdx = compCount - 1
  while compIdx >= 0:
    let rowOff = (compIdx + 1) * stride
    let chIdx = choice[rowOff + curSum]
    let cDots = compDotLists[compIdx]
    let asgn = allAssignList[compIdx][chIdx]
    for pos in 0 ..< cDots.len:
      workingPlacement[cDots[pos]] = asgn[pos]
    curSum = prevSum[rowOff + curSum]
    dec(compIdx)
  finalizeComponentPlacement()
  result = true
```

`runSubsetDp` merges witness mine counts up to `min(dotCount, targetHi)` instead of tracking all `dotCount` sums redundantly. Backpointers in `prevSum` and `choice` reconstruct one exact assignment across all components in `O(dotCount)`. If any sum falls inside `[targetLo, targetHi]`, `finalizeComponentPlacement` fills remaining mines on interior cells.

## Complexity

Let `C = H * W` (`C <= 2500`) be cells per board and `K` be remaining components. Let `B_d`, `B_p`, and `B_l` be the DFS, probe, and local-search budgets.

The table below gives time and space cost for each phase on one board.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk I/O and graph build | `O(C)` | `O(C)` |
| Rule A + pairwise propagation | `O(C * deg^2)` per queue pass | `O(C)` |
| Failed-literal probing | `O(B_p)` bounded | `O(C)` |
| Component DFS search | `O(B_d)` bounded | `O(C)` |
| Subset-sum DP | `O(K * N * W_c)` bounded | `O(K * N)` |
| Min-conflicts repair | `O(B_l)` bounded | `O(C)` |
| Total per case (capped) | `O(C + B_p + B_d + B_l)` | `O(C + K * N)` |

The shared pool bounds total work across all `t <= 500` cases, whereas naive exhaustive enumeration costs `O(2^C)` per board.

In short, flat arrays and bounded hybrid search keep runtime small while chasing exact zero-violation solutions.
