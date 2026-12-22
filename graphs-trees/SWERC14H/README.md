# SWERC14H — Money Transfers (SPOJ)

Problem URL: https://www.spoj.com/problems/SWERC14H/

## Problem

A graph lists undirected wire-transfer links between banks, each with a fixed base fee.
Find the largest positive integer tax added to every link so that a path using only SWERC banks is strictly cheaper between `X` and `Y` than every path using any outside bank.

The first line holds `N`, `P`, `X`, and `Y` (bank count, link count, source bank, and destination bank).
The next `P` lines hold `ai`, `bi`, and `ci` (endpoints and fixed transfer fee).
Then `M` follows, and the last line lists the `M` SWERC bank identifiers, always including `X` and `Y`.

Output the largest valid positive integer tax, `Infinity` if arbitrarily large taxes work, or `Impossible` if no positive integer tax works.

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Banks `N` and SWERC banks `M` | `2 <= M <= N <= 1000` |
| Links `P` | `1 <= P <= 10000` |
| Endpoints `X`, `Y`, `ai`, `bi` | `1..N`, `X != Y`, `ai != bi` |
| Base fee `ci` | `1 <= ci <= 1000000000` |
| Time limit | `1s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives six banks, eight links, and five SWERC banks.

```text
6 8 1 6
1 2 5
1 3 1
2 6 6
2 3 6
4 2 3
3 4 1
4 5 1
5 6 1
5
1 3 6 5 4
```

The sample output prints the largest working tax.

```text
3
```

## Idea

Adding a tax `f` to every link turns each path into a straight line `cost + steps * f`, like comparing phone plans with a fixed base price and a per-minute rate.
For each step count `k` from `1` to `N - 1`, dynamic programming (stepping by hop count) tracks the cheapest packed state `(2 * cost + allSwerc)` to reach every bank.

Partitioning links by whether their endpoints belong to SWERC removes branches from the inner loop.
Each recorded SWERC line `(steps, cost)` then yields a valid integer tax interval against all recorded outside lines.

Testing every possible tax value or enumerating all simple paths fails because `f` can approach `10^12` and graphs have exponentially many paths.
Packing base cost and ownership into one 64-bit integer keeps the entire pass compact, exact, and linear in `N * P`.

## Why It Works

1. Every link has weight `ci + f >= 2` for `f >= 1`, so any cheapest path has at most `N - 1` links.
2. Pack each walk state as `2 * cost + allSwerc`, where `allSwerc` is `1` when every visited bank belongs to SWERC and `0` otherwise.
   Because `0 < 1`, taking the minimum automatically breaks equal-cost ties in favor of outside paths.
3. If an outside walk of `k` links ties or beats a SWERC walk of `k` links, no tax `f` lets that SWERC walk win strictly.
   If a SWERC walk of `k` links beats every outside walk of `k` links, that outside walk can never beat the SWERC walk at any `f >= 0`.
4. Any walk reaching bank `v` at step `k` with state greater than or equal to an earlier `bestSoFar[v]` is dominated.
   Replacing its prefix with the earlier walk strictly reduces `cost + steps * f` for every `f >= 1` because both cost is no larger and hop count is strictly smaller.
5. Comparing one SWERC line `(s, cs)` against one outside line `(c, cc)` forces `cs + s * f < cc + c * f`.
   When `c > s`, the tax needs `f >= floor((cs - cc) / (c - s)) + 1` (if `cs > cc`).
   When `c < s`, the tax needs `f <= floor((cc - cs - 1) / (s - c))` (if `cc > cs`).
6. Taking the maximum valid upper bound across all SWERC lines handles disjoint winning intervals.
   If no outside line exists, or any SWERC line stays unbounded above, the answer is `Infinity`.
7. Costs reach at most `999 * 10^9 < 10^12`, so `2 * cost + 1 < 2 * 10^12` fits safely inside signed 64-bit integers with sentinel `1 shl 60`.

This table maps each variable in the inequality to its role.

| Term | Meaning |
| --- | --- |
| `swercSteps`, `swercCost` | Link count and base fee of a winning SWERC path |
| `compSteps`, `compCost` | Link count and base fee of an outside path |
| `lowFee` | Smallest positive integer tax where the SWERC path wins |
| `highFee` | Largest integer tax where the SWERC path wins |
| `infinityFee` | Sentinel `2^60` marking an unbounded upper tax limit |

All non-negative differences use standard integer division `div`, avoiding truncation bugs on negative numerators.

This worked example traces Sample 1 (`N = 6`, `X = 1`, `Y = 6`, SWERC = `{1, 3, 4, 5, 6}`).

| Step | `destState` | Kind | `baseCost` | Path |
| --- | --- | --- | --- | --- |
| `2` | `22` | `COMP` | `11` | `1 -> 2 -> 6` (`5 + 6`) |
| `4` | `9` | `SWERC` | `4` | `1 -> 3 -> 4 -> 5 -> 6` (`1 + 1 + 1 + 1`) |

For the SWERC line `(4, 4)` against outside line `(2, 11)`, `compSteps < swercSteps`, so `highFee = (11 - 4 - 1) div (4 - 2) = 3`.
Since `lowFee = 1 <= 3`, the largest valid tax is `3`.

## Code

Bulk input reads stdin once into a flat string in `64 KiB` chunks.

```nim
proc readAllInput(): string =
  result = ""
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead == 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + bytesRead)
    copyMem(addr result[oldLen], addr readChunk[0], bytesRead)
```

This avoids per-line syscall overhead and works across both older and newer Nim compilers.
Every chunk appends directly with `copyMem`, taking `O(bytes)` total time.

The hand scanner parses unsigned integers directly from byte indices without allocating token strings.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value = 0'i64
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10'i64 + int64(digit)
    inc scanPos
  result = value
```

Skipping all non-digit bytes handles blank lines, tabs, CRLF line endings, and leading spaces safely because every input value is positive.
Leading zeros multiply into `0` without overflow, and the scanner runs in `O(bytes)` total time.

The edge classifier splits links into three flat arrays based on SWERC membership.

```nim
    if firstSwerc and secondSwerc:
      bothSwercFrom.add(firstBank)
      bothSwercTo.add(secondBank)
      bothSwercCost.add(doubleCost)
    elif firstSwerc:
      crossSwercNode.add(firstBank)
      crossCompNode.add(secondBank)
      crossCost.add(doubleCost)
    elif secondSwerc:
      crossSwercNode.add(secondBank)
      crossCompNode.add(firstBank)
      crossCost.add(doubleCost)
    else:
      bothCompFrom.add(firstBank)
      bothCompTo.add(secondBank)
      bothCompCost.add(doubleCost)
```

Pre-storing `doubleCost = transferFee shl 1` keeps the parity bit untouched during additions.
Orienting cross links from `crossSwercNode` to `crossCompNode` limits bit clearing to one direction.

The hop-by-hop transition updates `nextDist` from `curDist` across all three partitions.

```nim
    for edgeIdx in 0 ..< crossLen:
      let swercNode = crossSwercNode[edgeIdx]
      let compNode = crossCompNode[edgeIdx]
      let doubleCost = crossCost[edgeIdx]
      let candToComp = (curDist[swercNode] and evenMask) + doubleCost
      if candToComp < nextDist[compNode]:
        nextDist[compNode] = candToComp
      let candToSwerc = curDist[compNode] + doubleCost
      if candToSwerc < nextDist[swercNode]:
        nextDist[swercNode] = candToSwerc
```

Entering an outside bank clears bit `0` via `evenMask = not 1'i64`, marking the walk as non-SWERC forever.
Because outside banks only ever hold even states and `infinityCost` is even, returning to a SWERC bank needs no mask.

The pruning pass drops dominated states and records surviving lines at `destBank`.

```nim
    var anyUpdated = false
    for bankId in 1 .. bankCount:
      let cand = nextDist[bankId]
      if cand < bestSoFar[bankId]:
        bestSoFar[bankId] = cand
        anyUpdated = true
      else:
        nextDist[bankId] = infinityCost

    let destState = nextDist[destBank]
    if destState < infinityCost:
      if (destState and 1'i64) == 1'i64:
        swercEdgesList.add(int64(steps))
        swercCostsList.add(destState shr 1)
      else:
        compEdgesList.add(int64(steps))
        compCostsList.add(destState shr 1)
```

Every `steps` value adds at most one line to either `swerc` or `comp`, never both.
Stopping when `anyUpdated` stays false ends early once no shorter base cost can improve any bank.

The interval loop checks every SWERC line against every outside line using exact integer bounds.

```nim
        if compSteps > swercSteps:
          if swercCost > compCost:
            let minNeeded = ((swercCost - compCost) div (compSteps - swercSteps)) + 1'i64
            if minNeeded > lowFee:
              lowFee = minNeeded
        elif compSteps < swercSteps:
          if compCost <= swercCost:
            highFee = 0'i64
            break
          let maxAllowed = (compCost - swercCost - 1'i64) div (swercSteps - compSteps)
          if maxAllowed < highFee:
            highFee = maxAllowed
        else:
          if compCost <= swercCost:
            highFee = 0'i64
            break
```

Guarding `swercCost > compCost` and `compCost > swercCost` ensures `div` always divides positive numerators by positive denominators.
The largest finite `highFee` with `lowFee <= highFee` wins, and any surviving `infinityFee` returns `Infinity` immediately.

## Complexity

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and integer scan | `O(inputBytes)` | `O(inputBytes)` |
| Edge partitioning | `O(P)` | `O(P)` |
| Hop-count dynamic programming | `O(N * P)` | `O(N)` |
| Interval intersection | `O(N^2)` | `O(N)` |
| Total | `O(N * P)` | `O(inputBytes + P)` |

With `N <= 1000` and `P <= 10000`, the worst case executes at most `10^7` undirected edge relaxations over flat arrays fitting inside L1 cache.
By contrast, checking taxes directly or enumerating simple paths requires exponential work or repeated graph searches up to `10^12`.

The program finishes in `O(N * P)` time with `O(inputBytes + P)` memory.
