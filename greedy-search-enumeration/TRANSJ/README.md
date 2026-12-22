# TRANSJ — Transportation (SPOJ)

https://www.spoj.com/problems/TRANSJ/

## Problem

An express train travels along stations numbered `0` through `m` with seat capacity `n`.
Each reservation asks to move `p` passengers from station `s` to station `d` for earning `p * (d - s)`.
You must accept or reject each reservation completely while keeping total passengers on every segment at most `n`.

Find the largest possible total earning for each input block.
Input consists of blocks starting with three integers: capacity `n`, final station `m`, and order count `k`.
The next `k` lines each give `s`, `d`, and `p`, and a block starting with `0 0 0` ends input.

Output one integer per block on its own line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Final station `m` | At most 7 |
| Orders per block `k` | At most 22 |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
10 3 4
0 2 1
1 3 5
1 2 7
2 3 10
10 5 4
3 5 10
2 4 9
0 2 5
2 5 8
0 0 0
```

Sample output:

```
19
34
```

## Idea

Meet in the middle splits the orders into two halves, like two teams packing opposite ends of the same train.
First, accept every order whose segments cannot overflow, and split the rest into independent groups of overlapping tight segments.
Then merge identical orders, compress redundant segments, generate valid half-subsets, and join the best compatible pair.

A direct search tries up to `2^22` subsets per block.
Splitting at most 22 orders into halves of size 11 cuts each side to at most `2^11 = 2048` states.
One or two shared tight segments join in near-linear time, while three or more use a bounding tree to prune dead branches.

## Why It Works

1. Any valid order has `0 <= s < d <= m` and `0 < p <= n`.
   Orders outside those bounds either earn zero or can never fit on the train.
2. If every segment covered by an order has total remaining demand at most its remaining capacity, accepting that order never blocks another order.
   Removing it reduces both demand and capacity on its segments, and its earning adds safely to `baseEarning`.
3. Every remaining order touches at least one tight segment where demand exceeds capacity.
   Orders that share no tight segment form independent connected components whose maximum earnings add together.
4. Let constraint `A` and constraint `B` be two tight segments in one component.
   If every order touching `B` also touches `A` and `cap[A] <= cap[B]`, then obeying `A` automatically obeys `B`, so `B` is redundant.
5. Orders with the same `earning`, `passengers`, and `constraintMask` contribute identical loads and earnings.
   Grouping them into one `OrderGroup` with count `maxCopies` avoids duplicate subsets in the half tables.
6. During the join, only segments where `leftMaxLoads[seg] + rightMaxLoads[seg] > constraintCaps[seg]` can overflow.
   All other segments are already satisfied by every pair of valid half-states.
7. Checking `leftLoad > cap - rightLoad` instead of `leftLoad + rightLoad > cap` avoids signed 64-bit overflow near `int64` limits.
8. When `joinCount` is 1, sorting both halves by load and scanning with a prefix maximum finds the exact optimum in one sweep.
   When `joinCount` is 2, a Fenwick tree (a compact prefix-maximum array) answers each second-segment cap query in logarithmic time.
9. When `joinCount` is 3 or more, `buildBvh` partitions the larger half by its widest load spread into boxes storing `maxEarning` and `minLoads`.
   Balanced median fallback keeps tree depth shallow on skewed weights, and `searchBvh` skips any box that cannot fit or beat `bestEarning`.

This table defines the key names used in the solution.

| Term | Meaning |
| --- | --- |
| `segmentCaps` | Remaining seat capacity on each track segment |
| `isOverloaded` | Marks segments whose total demand exceeds capacity without overflowing `int64` |
| `tightSegs` | Segments where remaining demand exceeds remaining capacity |
| `OrderGroup` | Merged identical orders with `maxCopies` capped by segment limits |
| `HalfState` | One valid subset earning and its loads across active constraints |
| `joinSegs` | Tight segments that can still overflow when combining both halves |
| `BvhNode` | Bounding box holding `maxEarning` and `minLoads` over a slice of states |
| `FenwickMax` | Prefix-maximum tree keyed by compressed loads on the second join segment |

For the first sample block (`n = 10, m = 3`), segment demands are `[1, 13, 15]`.
No order is forced in, and tight segments are `[1, 2]`.
This table lists every valid subset of the first block.

| Accepted orders | Segment loads | Total earning |
| --- | --- | --- |
| None | `[0, 0, 0]` | 0 |
| `(0, 2, 1)` | `[1, 1, 0]` | 2 |
| `(1, 3, 5)` | `[0, 5, 5]` | 10 |
| `(0, 2, 1), (1, 3, 5)` | `[1, 6, 5]` | 12 |
| `(1, 2, 7)` | `[0, 7, 0]` | 7 |
| `(0, 2, 1), (1, 2, 7)` | `[1, 8, 0]` | 9 |
| `(2, 3, 10)` | `[0, 0, 10]` | 10 |
| `(0, 2, 1), (2, 3, 10)` | `[1, 1, 10]` | 12 |
| `(1, 2, 7), (2, 3, 10)` | `[0, 7, 10]` | 17 |
| `(0, 2, 1), (1, 2, 7), (2, 3, 10)` | `[1, 8, 10]` | 19 |

For the second sample block (`n = 10, m = 5`), segment demands are `[5, 5, 17, 27, 18]`.
Order `(0, 2, 5)` covers only segments `0` and `1` with demand `5 <= 10`, so it is forced in for `baseEarning = 10`.
The remaining orders are `(3, 5, 10)`, `(2, 4, 9)`, and `(2, 5, 8)` on tight segments `[2, 3, 4]`, giving best total `34` from `(2, 5, 8)`.

## Code

The full program sits in [solution.nim](solution.nim).
It reads all input into one buffer with `loadInputBuffer`, parses signed 64-bit integers with `readNextInt64`, and flushes output in 256 KiB blocks via `appendInt64`.

First, `solveBlock` filters invalid orders, locks in forced accepts without overflowing `segmentDemand`, and splits remaining orders into connected components.

```nim
proc solveBlock(capacity: int64; stationCount: int; orders: seq[RawOrder]): int64 =
  var segmentCaps: array[maxSegments, int64]
  var segmentDemand: array[maxSegments, int64]
  var isOverloaded: array[maxSegments, bool]
  for segIndex in 0 ..< stationCount:
    segmentCaps[segIndex] = capacity
    segmentDemand[segIndex] = 0'i64
    isOverloaded[segIndex] = false

  var activeOrders = newSeqOfCap[RawOrder](orders.len)
  for order in orders:
    if order.startStation < 0 or order.destStation > stationCount:
      continue
    if order.destStation <= order.startStation:
      continue
    if order.passengers <= 0'i64 or order.passengers > capacity:
      continue
    var validOrder = order
    validOrder.earning = order.passengers * int64(order.destStation - order.startStation)
    activeOrders.add(validOrder)
    for segIndex in order.startStation ..< order.destStation:
      if isOverloaded[segIndex] or order.passengers > segmentCaps[segIndex] - segmentDemand[segIndex]:
        isOverloaded[segIndex] = true
      else:
        segmentDemand[segIndex] += order.passengers

  var baseEarning = 0'i64
  var removed = newSeq[bool](activeOrders.len)
  var progress = true
  while progress:
    progress = false
    for orderIndex in 0 ..< activeOrders.len:
      if removed[orderIndex]:
        continue
      let order = activeOrders[orderIndex]
      var fitsAll = true
      for segIndex in order.startStation ..< order.destStation:
        if isOverloaded[segIndex] or segmentDemand[segIndex] > segmentCaps[segIndex]:
          fitsAll = false
          break
      if fitsAll:
        removed[orderIndex] = true
        baseEarning += order.earning
        for segIndex in order.startStation ..< order.destStation:
          segmentCaps[segIndex] -= order.passengers
          segmentDemand[segIndex] -= order.passengers
        progress = true
```

Next, `solveComponent` drops redundant constraints, merges identical orders into `OrderGroup` entries, orders groups left-to-right along the track, and balances the half split.

```nim
  var constraintMasks: array[maxSegments, uint32]
  var constraintCaps: array[maxSegments, int64]
  var constraintCount = 0
  for firstIdx in 0 ..< rawCount:
    var dominated = false
    for secondIdx in 0 ..< rawCount:
      if secondIdx == firstIdx:
        continue
      if (rawMasks[secondIdx] and rawMasks[firstIdx]) == rawMasks[firstIdx]:
        if rawCaps[secondIdx] < rawCaps[firstIdx]:
          dominated = true
          break
        if rawCaps[secondIdx] == rawCaps[firstIdx]:
          if rawMasks[secondIdx] != rawMasks[firstIdx] or secondIdx < firstIdx:
            dominated = true
            break
    if not dominated:
      constraintMasks[constraintCount] = rawMasks[firstIdx]
      constraintCaps[constraintCount] = rawCaps[firstIdx]
      inc constraintCount
```

Then `generateHalfStates` expands each group up to its remaining copy limit, keeping only valid states.

```nim
    for stateIndex in 0 ..< prevCount:
      let baseState = result[stateIndex]
      var copyLimit = group.maxCopies
      for idx in 0 ..< activeCount:
        let segIndex = activeConstraints[idx]
        let fitCount = int((constraintCaps[segIndex] - baseState.loads[segIndex]) div group.passengers)
        if fitCount < copyLimit:
          copyLimit = fitCount
      if copyLimit <= 0:
        continue
      var nextState = baseState
      for copyNumber in 1 .. copyLimit:
        nextState.earning += group.earning
        for idx in 0 ..< activeCount:
          let segIndex = activeConstraints[idx]
          let updatedLoad = nextState.loads[segIndex] + group.passengers
          nextState.loads[segIndex] = updatedLoad
          if updatedLoad > maxLoads[segIndex]:
            maxLoads[segIndex] = updatedLoad
        result.add(nextState)
```

For two join constraints, `solveComponent` sweeps `leftStates` downward by the first load and queries `FenwickMax` on the second load.

```nim
    var fenwick = initFenwickMax(uniqueSecond.len)
    var bestEarning = 0'i64
    var rightIndex = 0
    for leftIndex in countdown(leftStates.len - 1, 0):
      let leftState = leftStates[leftIndex]
      let firstRemain = firstCap - leftState.loads[firstSeg]
      while rightIndex < rightStates.len and rightStates[rightIndex].loads[firstSeg] <= firstRemain:
        let compPos = upperBoundInt64(uniqueSecond, rightStates[rightIndex].loads[secondSeg])
        updateFenwickMax(fenwick, compPos, rightStates[rightIndex].earning)
        inc rightIndex
      let secondLimit = secondCap - leftState.loads[secondSeg]
      let queryPos = upperBoundInt64(uniqueSecond, secondLimit)
      if queryPos > 0:
        let bestRight = queryFenwickMax(fenwick, queryPos)
        if bestRight >= 0'i64:
          let combined = leftState.earning + bestRight
          if combined > bestEarning:
            bestEarning = combined
    return bestEarning
```

For three or more join constraints, `searchBvh` traverses the higher-earning child first and prunes boxes that overflow any segment or cannot improve `bestEarning`.

```nim
proc searchBvh(
  nodes: seq[BvhNode];
  rightStates: seq[HalfState];
  nodeIndex: int;
  leftState: HalfState;
  joinCaps: array[maxSegments, int64];
  joinCount: int;
  bestEarning: var int64
) =
  let node = nodes[nodeIndex]
  if node.maxEarning <= bestEarning - leftState.earning:
    return
  for segIndex in 0 ..< joinCount:
    if node.minLoads[segIndex] > joinCaps[segIndex] - leftState.loads[segIndex]:
      return
  if node.leftChild < 0:
    for stateIndex in node.firstIndex ..< node.lastIndex:
      let candidate = rightStates[stateIndex]
      let combined = leftState.earning + candidate.earning
      if combined <= bestEarning:
        continue
      var fits = true
      for segIndex in 0 ..< joinCount:
        if candidate.loads[segIndex] > joinCaps[segIndex] - leftState.loads[segIndex]:
          fits = false
          break
      if fits:
        bestEarning = combined
    return
  let firstChild = node.leftChild
  let secondChild = node.rightChild
  if nodes[firstChild].maxEarning >= nodes[secondChild].maxEarning:
    searchBvh(nodes, rightStates, firstChild, leftState, joinCaps, joinCount, bestEarning)
    searchBvh(nodes, rightStates, secondChild, leftState, joinCaps, joinCount, bestEarning)
  else:
    searchBvh(nodes, rightStates, secondChild, leftState, joinCaps, joinCount, bestEarning)
    searchBvh(nodes, rightStates, firstChild, leftState, joinCaps, joinCount, bestEarning)
```

## Complexity

Let `k` be the order count in a block (`k <= 22`), `m` be the station count (`m <= 7`), and `S = max(|leftStates|, |rightStates|) <= 2^(ceil(k / 2)) <= 2048`.

Per block, the solver builds two half tables in `O(m * S)` time.
It joins them in `O(S)` (`joinCount = 0`), `O(S log S)` (`joinCount = 1` or `2`), or pruned `O(m * S^2)` worst-case time (`joinCount >= 3`).

This table summarizes the time and space costs per block and for IO.

| Phase | Time | Space |
| --- | --- | --- |
| Filtering, forced accepts, components | `O(k^2 * m)` | `O(k + m)` |
| Half-table generation | `O(m * S)` | `O(m * S)` |
| Join, `joinCount = 0` | `O(S)` | `O(1)` |
| Join, `joinCount = 1` | `O(S log S)` | `O(S)` |
| Join, `joinCount = 2` | `O(S log S)` | `O(S)` |
| Join, `joinCount >= 3` (BVH worst case) | `O(m * S^2)` | `O(S)` |
| Buffered IO over `B` input bytes | `O(B)` | `O(B)` |

With `k <= 22` and `m <= 7`, peak table memory stays under 1 MB per block.
The `joinCount <= 2` fast paths finish in logarithmic factor time, and the bounding tree cuts most dead branches when three or more segments overlap.
