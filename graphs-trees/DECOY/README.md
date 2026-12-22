# DECOY — Decoys and Diversions (SPOJ)

https://www.spoj.com/problems/DECOY/

## Problem

Two players alternate moves across two separate directed graphs (fields). On each turn, a player picks one field and moves that field's token along one outgoing directed road. A player with no legal move on either field loses, and infinite optimal play ends in a deadlock.

Input starts with integer `T`, the number of test cases. Each test case holds two fields.

Each field begins with `N` (`1 <= N <= 100`) and `M` (`1 <= M <= 10000`). Next follow `M` directed roads `u v` (`1 <= u, v <= N`). Both tokens begin at node `1`.

For each test case, print one line for the first player's outcome: `I lose`, `I win`, or `Deadlock`.

The table summarizes the input limits and judge constraints.

| Parameter | Limit |
| --- | --- |
| Locations per field (`N`) | `1 <= N <= 100` |
| Roads per field (`M`) | `1 <= M <= 10000` |
| Road endpoints (`u`, `v`) | `1 <= u, v <= N` |
| Starting location | `1` in both fields |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Each field fits inside two 64-bit integers per node because `N <= 100`.

Sample input:

```
3
2 1
1 2
2 1
1 2
2 2
1 2
2 1
2 1
1 2
3 2
1 2
2 3
2 1
1 2
```

Sample output:

```
I lose
Deadlock
I win
```

## Idea

Think of each field as a maze where every room gets a simple Nim heap size, or `infinity` when loops stop a forced finish. By Smith's theorem (the generalization of Sprague-Grundy numbers to directed graphs with cycles), we score each field alone and compare the two starts. Bitmasks pack each row into two 64-bit words, costing `O(N^2 / 64)` per round instead of scanning the `N1 * N2` product graph.

## Why It Works

1. A finite score `k` means node `u` behaves exactly like a Nim heap of size `k` against any finite heap.
2. Round `k` assigns score `k` to remaining nodes meeting three rules: edges to all scores below `k`, no edge to `k`, and every remaining neighbor reaches `k`.
3. Any node left unassigned after no new node can take the next score receives `infinity`.
4. The sum rule combines the two starting nodes using only their scores and finite neighbor sets.

The table lists every outcome case for starting nodes `u` (field 1) and `v` (field 2).

| Field 1 score `g1(u)` | Field 2 score `g2(v)` | Extra condition | Outcome |
| --- | --- | --- | --- |
| Finite `x` | Finite `x` | None | `I lose` |
| Finite `x` | Finite `y` | `x != y` | `I win` |
| Finite `x` | `infinity` | Node `v` has an edge to score `x` | `I win` |
| Finite `x` | `infinity` | No edge from `v` to score `x` | `Deadlock` |
| `infinity` | Finite `y` | Node `u` has an edge to score `y` | `I win` |
| `infinity` | Finite `y` | No edge from `u` to score `y` | `Deadlock` |
| `infinity` | `infinity` | None | `Deadlock` |

If field 1 produces finite score `x`, field 2 stops after round `x` because any finite score above `x` already implies an edge to `x`.

Consider field 1 with 4 nodes and roads `1 -> 2`, `2 -> 1`, `1 -> 3`, and `3 -> 4`.

- Round `k = 0`: node `4` has no outgoing roads, so `g1(4) = 0`.
- Round `k = 1`: node `3` points only to node `4` (score `0`), so `g1(3) = 1`.
- Round `k = 2`: no unassigned node reaches both scores `0` and `1`, so `g1(1) = infinity` and `g1(2) = infinity`.
- Node `1` keeps finite neighbor score `{1}` through road `1 -> 3`.

Pairing this field with `1 -> 2` (`g2(1) = 1`) hits `{1}`, so the first player moves `1 -> 3` and prints `I win`. Pairing it with `1 -> 2 -> 3` (`g2(1) = 0`) misses `{1}`, so the outcome is `Deadlock`.

## Code

Each block below matches `solution.nim` verbatim.

### Bitset Graph Storage and Scanner

```nim
proc readField(
  inputData: string,
  scanPos: var int,
  nodeCount: var int,
  outAdjLo: var array[maxNodes, uint64],
  outAdjHi: var array[maxNodes, uint64],
  revAdjLo: var array[maxNodes, uint64],
  revAdjHi: var array[maxNodes, uint64]
) =
  nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nextInt(inputData, scanPos)
  for nodeIdx in 0 ..< nodeCount:
    outAdjLo[nodeIdx] = 0'u64
    outAdjHi[nodeIdx] = 0'u64
    revAdjLo[nodeIdx] = 0'u64
    revAdjHi[nodeIdx] = 0'u64
  for edgeIdx in 0 ..< edgeCount:
    let srcNode = nextInt(inputData, scanPos) - 1
    let dstNode = nextInt(inputData, scanPos) - 1
    if dstNode < lowerWordLimit:
      outAdjLo[srcNode] = outAdjLo[srcNode] or (1'u64 shl dstNode)
    else:
      outAdjHi[srcNode] = outAdjHi[srcNode] or (1'u64 shl (dstNode - lowerWordLimit))
    if srcNode < lowerWordLimit:
      revAdjLo[dstNode] = revAdjLo[dstNode] or (1'u64 shl srcNode)
    else:
      revAdjHi[dstNode] = revAdjHi[dstNode] or (1'u64 shl (srcNode - lowerWordLimit))
```

This routine stores outgoing and reverse adjacency in two 64-bit masks per node. Duplicate edges merge automatically, and self-loops stay set so they force `infinity`. Cost is `O(N + M)`.

### Smith Value Computation

```nim
  while groundValue <= roundLimit and (remLo or remHi) != 0'u64:
    var candLo = hasAllLessLo and remLo
    var candHi = hasAllLessHi and remHi
    if (candLo or candHi) == 0'u64:
      break
    var badLo = remLo
    var badHi = remHi
```

`candLo`/`candHi` holds unassigned nodes that already have an edge to every score below `groundValue`. `badLo`/`badHi` holds remaining nodes without an edge to the current score. Loop terminates once `roundLimit` passes, all nodes finish, or no candidate remains.

```nim
    var curKLo = 0'u64
    var curKHi = 0'u64
    while queueHead < queueTail:
      let chosen = readyQueue[queueHead]
      inc queueHead
      if chosen < lowerWordLimit:
        let bit = 1'u64 shl chosen
        if (candLo and bit) == 0'u64:
          continue
        candLo = candLo and (not bit)
        remLo = remLo and (not bit)
        badLo = badLo and (not bit)
        curKLo = curKLo or bit
      else:
        let bit = 1'u64 shl (chosen - lowerWordLimit)
        if (candHi and bit) == 0'u64:
          continue
        candHi = candHi and (not bit)
        remHi = remHi and (not bit)
        badHi = badHi and (not bit)
        curKHi = curKHi or bit
      values[chosen] = groundValue
      let predLo = revAdjLo[chosen]
      let predHi = revAdjHi[chosen]
      candLo = candLo and (not predLo)
      candHi = candHi and (not predHi)
      var newOkLo = predLo and badLo
      var newOkHi = predHi and badHi
      badLo = badLo and (not newOkLo)
      badHi = badHi and (not newOkHi)
```

Each popped node gets score `groundValue` if it was not already disqualified by an earlier assignment. Its predecessors leave `candLo`/`candHi` because they now reach `groundValue`, and leave `badLo`/`badHi` for the same reason. Checking `cand` on pop avoids duplicate assignments.

```nim
    if (curKLo or curKHi) == 0'u64:
      break
    if values[0] != unsetValue:
      break
```

An empty round proves no higher finite score can exist. Stopping as soon as node `1` (index `0`) receives a score avoids unneeded rounds.

### Combining Both Fields and Buffered Output

```nim
    if firstVal != unsetValue:
      let secondLimit = if firstVal < count2: firstVal else: count2 - 1
      computeSmithValues(count2, outAdjLo2, outAdjHi2, revAdjLo2, revAdjHi2, values2, secondLimit)
      let secondVal = values2[0]
      if secondVal == firstVal:
        outputBuffer.add(loseLine)
      elif secondVal != unsetValue:
        outputBuffer.add(winLine)
      elif startHasNeighborValue(outAdjLo2, outAdjHi2, values2, firstVal):
        outputBuffer.add(winLine)
      else:
        outputBuffer.add(drawLine)
    else:
      computeSmithValues(count2, outAdjLo2, outAdjHi2, revAdjLo2, revAdjHi2, values2, count2 - 1)
      let secondVal = values2[0]
      if secondVal == unsetValue:
        outputBuffer.add(drawLine)
      elif startHasNeighborValue(outAdjLo1, outAdjHi1, values1, secondVal):
        outputBuffer.add(winLine)
      else:
        outputBuffer.add(drawLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

When `firstVal` is finite, field 2 stops after round `min(firstVal, count2 - 1)` and checks `startHasNeighborValue` if `values2[0]` stayed unset. When `firstVal` is `infinity`, field 1 ran to completion so `startHasNeighborValue` checks field 1 against `secondVal`. Output flushes in `262144`-byte blocks with one final flush after the loop.

## Complexity

The table reports time and space for one test case with `N1, N2 <= 100` and `M1, M2 <= 10000`.

| Phase | Time | Space |
| --- | --- | --- |
| Read both fields into bitsets | `O(N1 + N2 + M1 + M2)` | `O(N1 + N2)` words |
| Smith value rounds per field | `O(N^2 * N / 64)` worst case | `O(N)` words |
| Combine starting states | `O(N)` | `O(1)` |
| Total per test case | `O(M1 + M2 + N1^3 / 64 + N2^3 / 64)` | `O(N1 + N2)` extra |

Bulk input stores `inputData` in `O(input bytes)` memory, and block output bounds `outputBuffer` at `262144` bytes. Product-graph retrograde search visits `O(N2 * M1 + N1 * M2)` edges. Independent bitset rounds keep work small.
