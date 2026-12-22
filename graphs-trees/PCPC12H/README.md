# PCPC12H — Beggars (SPOJ)

https://www.spoj.com/problems/PCPC12H/

## Problem

Two beggars visit mosques placed along a straight line to collect the largest combined sum of money. Each mosque gives its money once if at least one beggar stands there when its prayer ends.

Input holds multiple test cases ending with a line containing `0`. Each case starts with `n` (`1 <= n <= 100`), followed by `n` lines of three 32-bit signed integers `x`, `t`, and `m`. Here `x` is the mosque position, `t` is the end time, and `m` is the money.

Travel from mosque `a` to mosque `b` takes `|x_a - x_b|` time units. Collection takes zero time, and both beggars start at any mosque they choose. Output one integer per test case: the largest total money both beggars collect together.

This table lists the problem bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Mosques per test case (`n`) | `1 <= n <= 100` |
| Input integers (`x`, `t`, `m`) | 32-bit signed (`-2147483648` to `2147483647`) |
| Termination marker | `n = 0` (not processed) |
| Time limit | `2s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

The sample input gives three cases and terminates with `0`.

```text
3
7 6 19
2 3 18
9 8 13
4
1 4 5
3 4 5
2 5 5
4 5 5
4
1 4 5
3 4 5
2 5 5
5 5 5
0
```

The sample output prints one maximum sum per test case.

```text
50
20
15
```

## Idea

Solve this as two flow paths in a network, like routing two delivery trucks that can trade an overlapping stop for a better split. Picking the best single route and locking it fails when that route cuts across two better parallel routes. A min-cost two-unit flow (two disjoint DAG paths) lets the second route undo parts of the first.

Sort profitable mosques (`m > 0`) by end time `t` and tie-break by position `x`. Two coordinate keys (`diffKey = t - x` and `sumKey = t + x`) replace the absolute-value check with two comparisons.

First, a topological pass finds the best single path and Johnson potentials (offsets that keep residual edge costs non-negative). Then one Dijkstra pass on the residual graph finds the best second augmentation.

Each test case costs `O(n^2)` time, which beats an `O(n^3)` two-state dynamic program when `n = 100` repeats many times. The two-pass flow finds the exact global maximum in two clean scans.

## Why It Works

1. Skipping a mosque with `m <= 0` loses no revenue and stays feasible by the triangle inequality.
2. Travel `|x_j - x_i| <= t_j - t_i` holds iff `t_i-x_i <= t_j-x_j` and `t_i+x_i <= t_j+x_j`.
3. Adding both bounds gives `2*t_i <= 2*t_j`, so sorting by `(t, x)` is a valid topological order.
4. Split each mosque `i` into `inNode` and `outNode` with a unit-capacity edge of cost `-m_i`.
5. Every mosque earns its money at most once because that internal edge has capacity one.
6. The first DAG pass sets `potential[node]`, making every residual cost `rawCost + potential[u] - potential[v] >= 0`.
7. One Dijkstra pass finds the best residual augmentation, which we accept only when its real cost is negative.
8. All keys and sums use `int64` because `int32` differences and `100*(2^31-1)` exceed 32-bit range.

This table lists the terms in the flow model and their exact meanings.

| Term | Formula or Role |
| :--- | :--- |
| `diffKey[i]` | `endTime[i] - coordX[i]` (forward reach bound) |
| `sumKey[i]` | `endTime[i] + coordX[i]` (backward reach bound) |
| `canReach(i, j)` | `diffKey[i] <= diffKey[j]` and `sumKey[i] <= sumKey[j]` |
| `inNode` -> `outNode` | Capacity `1`, cost `-reward[i]` (collect mosque `i` once) |
| `outNode(i)` -> `inNode(j)` | Capacity `1`, cost `0` (travel from `i` to `j`) |
| `secondRealCost` | `distCost[sinkNode] + potential[sinkNode]` (true cost of path two) |

Each term maps straight to a constant-size array slot without dynamic allocation.

This table walks through a five-mosque trap where taking the best single path first fails.

| Mosque | `x` | `t` | `m` | `diffKey` (`t - x`) | `sumKey` (`t + x`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `a1` | `0` | `2` | `10` | `2` | `2` |
| `b1` | `5` | `5` | `10` | `0` | `10` |
| `m` | `0` | `5` | `5` | `5` | `5` |
| `a2` | `-4` | `6` | `10` | `10` | `2` |
| `b2` | `2` | `10` | `10` | `8` | `12` |

The five valid travel edges are `a1 -> m`, `a1 -> a2`, `a1 -> b2`, `b1 -> b2`, and `m -> b2`. The best single path is `a1 -> m -> b2` for `25`, leaving `b1` and `a2` disconnected (greedy total `35`).

The second pass walks `b1 -> b2 -> [undo m] -> [undo a1 -> m] -> a2`. It cancels `m` (`+5`) and adds `b1` and `a2` (`-20`), reaching `40`.

## Code

Bulk input reads stdin in `256 KiB` chunks and parses signed 32-bit integers into `int64` with zero allocations.

```nim
proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - ZeroAscii)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true
```

Checking `ch > ' '` skips spaces, tabs, blank lines, and carriage returns across chunk boundaries. Using `int64` for `acc` prevents overflow on `-2147483648`, and the loop ends cleanly when input lacks a trailing newline.

Buffered output collects answers in a `256 KiB` array and flushes before `FlushMargin` bytes remain.

```nim
proc writeIntLine(value: int64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()

  var cur = value
  if cur == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return

  if cur < 0'i64:
    outputBuf[outputPos] = '-'
    inc outputPos
    cur = -cur

  var digits: array[24, char]
  var digitCount = 0
  while cur > 0'i64:
    let quotient = cur div 10'i64
    let digit = int(cur - quotient * 10'i64)
    digits[digitCount] = char(ZeroAscii + digit)
    inc digitCount
    cur = quotient

  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digits[digitCount]
    inc outputPos

  outputBuf[outputPos] = '\n'
  inc outputPos
```

Extracting digits with `div` avoids the `%` operator and handles sums above 32-bit range. The main driver calls `flushOutput()` once after the last test case.

Insertion sort orders mosques by `(endTime, coordX)`, and `canReach` converts travel feasibility into two `int64` comparisons.

```nim
proc canReach(srcIdx, dstIdx: int): bool {.inline.} =
  result = diffKey[srcIdx] <= diffKey[dstIdx] and sumKey[srcIdx] <= sumKey[dstIdx]
```

Because `diffKey` and `sumKey` are `int64`, subtracting `int32` extremes never wraps. Equal `(x, t)` mosques form a valid chain in sorted order so one beggar can collect both.

The first pass runs a topological sweep over `0 .. count - 1` to compute `potential`, `firstCost`, and the exact first path.

```nim
  for idx in 0 ..< count:
    let inNode = 1 + idx
    let outNode = 1 + count + idx

    if potential[inNode] > 0'i64:
      potential[inNode] = 0'i64
      firstParent[inNode] = sourceNode

    let outCand = potential[inNode] - reward[idx]
    potential[outNode] = outCand
    firstParent[outNode] = inNode

    if outCand < potential[sinkNode]:
      potential[sinkNode] = outCand
      firstParent[sinkNode] = outNode

    for dstIdx in idx + 1 ..< count:
      if canReach(idx, dstIdx):
        let dstIn = 1 + dstIdx
        if outCand < potential[dstIn]:
          potential[dstIn] = outCand
          firstParent[dstIn] = outNode
```

Each `outNode` receives its distance from its sole incoming `inNode`, keeping the sweep tight. Every edge relaxation enforces `potential[u] + rawCost >= potential[v]`, so all reduced costs stay non-negative.

Walking `firstParent` back marks the first path in `onFirstPath`, `prevOnFirst`, and `nextOnFirst`. Then one `O(V^2)` Dijkstra pass scans the residual graph without an explicit edge list.

```nim
  var totalCost = firstCost
  if distCost[sinkNode] < InfCost:
    let secondRealCost = distCost[sinkNode] + potential[sinkNode]
    if secondRealCost < 0'i64:
      totalCost += secondRealCost

  result = -totalCost
```

Converting back with `potential[sinkNode]` restores the true cost of the second augmentation. If no negative-cost augmentation exists, the answer keeps the first path alone.

The driver filters out mosques with `gain <= 0` and stops when `rawCount == 0`.

```nim
proc solveAll() =
  var rawCount = 0'i64
  while readNextInt(rawCount):
    if rawCount == 0'i64:
      break
    let totalMosques = int(rawCount)
    var keptCount = 0
    for idx in 0 ..< totalMosques:
      var posX = 0'i64
      var finishT = 0'i64
      var gain = 0'i64
      if not readNextInt(posX):
        break
      if not readNextInt(finishT):
        break
      if not readNextInt(gain):
        break
      if gain > 0'i64:
        coordX[keptCount] = posX
        endTime[keptCount] = finishT
        reward[keptCount] = gain
        inc keptCount
    writeIntLine(solveCase(keptCount))

  flushOutput()
```

Dropping non-positive mosques before sorting shrinks the graph and returns `0` when no mosque pays out. The final `flushOutput()` pushes any remaining bytes in `outputBuf` to stdout.

## Complexity

Total work per test case is `O(n^2)` time and `O(n)` space using fixed global arrays.

This table breaks down time and space across each phase for one case of `n` profitable mosques.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Sort by `(endTime, coordX)` | `O(n^2)` | `O(n)` |
| First DAG shortest path and potentials | `O(n^2)` | `O(n)` |
| Second residual Dijkstra (`V = 2n + 2`) | `O(n^2)` | `O(n)` |
| Total per test case | `O(n^2)` | `O(n)` |
| Input and output buffers | `O(bytes)` | `512 KiB` fixed |

A naive two-state dynamic program needs `O(n^3)` time per test case, while this two-unit flow finishes each case in `O(n^2)` time with tiny static memory.
