# MGAME — Enjoying a Multiplayer Game (SPOJ)

https://www.spoj.com/problems/MGAME/

## Problem

Each test case gives a directed graph of `n` players.
Every player lists the opponents they can eliminate from their spot.

Each second, every living player with at least one living target shoots one target.
Hit players are eliminated right after all shots in that second.
The game stops when no surviving player has a living target.

For each case, print `case i Y` or `case i N`.
When answering `Y`, print a long scenario followed by a short scenario.
Each scenario starts with its round count `t` (`0 <= t <= n - 1`).
Each next line prints one target per active player in input order.
The case score is `tmax / tmin - 1`.

| Item | Value |
| --- | --- |
| Test cases `t` | `100` |
| Players `n` | `2 <= n <= 500` |
| Time limit | `3009 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Sample input:

```
1
4
2 2 3
2 1 3
3 1 2 4
1 3
```

Sample output:

```
case 1 Y
2
3 3 4 3
2 1
1
2 1 4 3
```

## Idea

Every round chooses a shot assignment from active players to living targets.
Long games want to kill as few players per round as possible.
Short games want to kill edges fast so the graph empties in fewer rounds.

Store both outgoing and incoming edges in 512-bit arrays (`8` `uint64` words).
Each graph fits in `32 KB` per direction, so set operations stay fast.

For long games, peel any sink that every active player can hit.
Otherwise compute a small hitting set with forced targets and several greedy modes.
For short games, pre-assign forced shots and match active targets first with Kuhn's algorithm.
Try vertex covers built from independent sets to catch one-round endings.

## Why It Works

1. Any valid round corresponds to picking one living out-neighbor per active player.
2. If an inactive player is reachable by every active player, killing it alone adds one round safely.
3. A player with one living target must shoot that target, so both long and short solvers fix it first.
4. For long games, covering all active players with a hitting set defines a valid round.
5. When assigning shots inside that hitting set, preferring already-hit targets lets unused targets survive.
6. For short games, the subsets of targets matchable into active players form a transversal matroid.
7. Running Kuhn's augmenting paths in descending target priority gives a maximum-weight, maximum-cardinality kill set.
8. Any unmatched active player already has all living targets inside the matched set, so its shot stays valid.
9. If a vertex cover is matchable into active players, killing it leaves an independent set and ends the game in one round.
10. When a graph has zero edges, the solver prints `case i N` to avoid dividing by zero.
11. All random restarts use a fixed per-case seed and deterministic work caps, so output stays repeatable.

| Term | Meaning |
| --- | --- |
| `outAdj`, `inAdj` | Outgoing and incoming adjacency bitsets (`8` words per player) |
| `curAlive`, `curActive` | Bitsets of surviving players and surviving shooters |
| `curOutDeg`, `curInDeg` | Live out-degree and live active in-degree maintained on each kill |
| `matchShooter`, `matchTarget` | Current bipartite matching between active shooters and targets |
| `coverMask` | Candidate vertex cover used to prioritize short-game kills |
| `workBudget`, `kuhnWork` | Deterministic operation counters that bound runtime |

The sample graph has four players with edges `1->{2,3}`, `2->{1,3}`, `3->{1,2,4}`, and `4->{3}`.
In the long scenario, round 1 shoots `3 3 4 3`, killing `{3, 4}`.
Round 2 shoots `2 1`, killing `{1, 2}` and ending the game in `2` seconds.
In the short scenario, round 1 shoots `2 1 4 3`, killing all four players in `1` second.
The score is `2 / 1 - 1 = 1.00`.

## Code

Bitset storage and scenario containers:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxPlayers = 500
  WordCount = 8
  FlushLimit = 65536
  MaxStoredShots = MaxPlayers * MaxPlayers

type
  Bitset = array[WordCount, uint64]
  Scenario = object
    length: int
    roundCount: array[MaxPlayers, int16]
    roundOffset: array[MaxPlayers, int32]
    shots: array[MaxStoredShots, int16]

proc ctz64(x: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcnt64(x: uint64): cint {.importc: "__builtin_popcountll", nodecl.}
```

Incremental state updates when a target is eliminated:

```nim
proc killVertex(v: int) {.inline.} =
  if not bsTest(curAlive, v):
    return
  bsReset(curAlive, v)
  let wasActive = bsTest(curActive, v)
  if wasActive:
    bsReset(curActive, v)
    for w in 0..<wordLimit:
      var x = outAdj[v][w] and curAlive[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        dec curInDeg[u]
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and curActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      dec curOutDeg[u]
      if curOutDeg[u] == 0:
        bsReset(curActive, u)
        for ww in 0..<wordLimit:
          var y = outAdj[u][ww] and curAlive[ww]
          while y != 0'u64:
            let z = (ww shl 6) + int(ctz64(y))
            y = y and (y - 1'u64)
            dec curInDeg[z]
```

Sink peeling check for the long-game solver:

```nim
proc pickSinkCoveringAll(): int =
  for w in 0..<wordLimit:
    var x = curAlive[w] and not curActive[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      inc workBudget
      if curInDeg[v] > 0 and bsSubsetOf(curActive, inAdj[v]):
        return v
  result = -1
```

Early exits and bounded restarts in `solveMax`:

```nim
proc solveMax() =
  bestMax.length = -1
  workBudget = 0
  let deterministicModes = [0, 1, 2, 3, 4, 7]
  for m in deterministicModes:
    initState()
    let provablyMax = runMaxFromCurrent(m, 0)
    if provablyMax or bestMax.length == nPlayers - 1:
      return
    if totalEdges == nPlayers * (nPlayers - 1):
      return
    if workBudget >= maxWorkLimit:
      return
  var restarts = 0
  let maxRestarts = if nPlayers <= 80: 32 elif nPlayers <= 200: 18 else: 8
  while restarts < maxRestarts and workBudget < maxWorkLimit:
    let mode = if restarts mod 3 == 0: 5 elif restarts mod 3 == 1: 6 else: 8
    initState()
    discard runMaxFromCurrent(mode, 0)
    if bestMax.length == nPlayers - 1:
      return
    inc restarts
  if bestMax.length >= 4 and workBudget < maxWorkLimit:
    var branchTries = 0
    while branchTries < 16 and workBudget < maxWorkLimit:
      let cut = 1 + randMod(bestMax.length - 1)
      copyScenario(curScenario, bestMax)
      replayPrefixTo(bestMax, cut)
      let mode = if branchTries mod 2 == 0: 6 else: 8
      discard runMaxFromCurrent(mode, cut)
      inc branchTries
```

Bitset augmenting path search for the short-game matching:

```nim
proc tryAugment(v: int): bool =
  inc kuhnWork
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and unvisLeft[w]
    if x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      if matchShooter[u] == -1:
        unvisLeft[w] = unvisLeft[w] and not (1'u64 shl (u and 63))
        matchShooter[u] = int16(v)
        matchTarget[v] = int16(u)
        return true
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and unvisLeft[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if not bsTest(unvisLeft, u):
        continue
      bsReset(unvisLeft, u)
      let prevT = int(matchShooter[u])
      if prevT == -1 or tryAugment(prevT):
        matchShooter[u] = int16(v)
        matchTarget[v] = int16(u)
        return true
  result = false
```

Case dispatch in `main`:

```nim
    if totalEdges == 0:
      appendStr("case ")
      appendIntRaw(caseIdx)
      appendStr(" N\n")
      continue

    rngState = uint64(caseIdx) * 0x9E3779B97F4A7C15'u64 + 0xBF58476D1CE4E5B9'u64
    solveMin()
    rngState = uint64(caseIdx) * 0xD1B54A32D192ED03'u64 + 0x94D049BB133111EB'u64
    solveMax()

    if bestMin.length <= 0 or bestMax.length <= 0:
      appendStr("case ")
      appendIntRaw(caseIdx)
      appendStr(" N\n")
      continue

    appendStr("case ")
    appendIntRaw(caseIdx)
    appendStr(" Y\n")
    if bestMax.length >= bestMin.length:
      emitScenario(bestMax)
      emitScenario(bestMin)
    else:
      emitScenario(bestMin)
      emitScenario(bestMax)
```

## Complexity

Let `n <= 500`, `W = ceil(n / 64) <= 8`, and `B` be the deterministic per-case work cap.

| Phase | Time | Space |
| --- | --- | --- |
| Parse graph into bitsets | `O(n^2)` | `O(n * W)` |
| Maintain live degrees | `O(n^2 / 64)` per rollout | `O(n)` |
| Long-game solver (`solveMax`) | `O(B * W)` bounded | `O(n^2)` stored best |
| Short-game solver (`solveMin`) | `O(B * W)` bounded | `O(n^2)` stored best |
| Output streaming | `O(output bytes)` | `O(1)` (`64 KB` buffer) |

Both adjacency matrices fit in `64 KB` total, keeping bitset scans inside cache.
Deterministic work caps keep `100` mixed large cases well below the `3009 ms` limit.
