# GNTFNTN — Giant fountain (SPOJ)

Problem URL: https://www.spoj.com/problems/GNTFNTN/

## Problem

A fountain has $N$ levels numbered $1$ to $N$ from top to bottom above an infinite tank. The input gives $K$ contiguous blocks $(l_i, c_i)$ with $\sum l_i = N$ and block capacity $c_i$.

Then $M$ operations $(s_i, e_i, w_i)$ add $w_i$ units of water to every level from $s_i$ through $e_i$. Excess water above a level's capacity overflows down to the next level, and excess from level $N$ enters the tank.

There are at most $10$ test cases with $N \le 2 \times 10^8$, $K \le 2000$, $M \le 10^4$, $c_i \le 10^8$, and $w_i \le 10^6$. For each test case, print the tank overflow and the count of completely filled levels.

## Idea

Pour order does not change the final state because water moves only downward. Compress the level indices using all block boundaries and pour interval endpoints $[s_i, e_i + 1)$.

This creates at most $K + 2M + 1 \le 22{,}001$ coordinates. Between any two adjacent coordinates, every level shares the same capacity $c$ and the same total added water $a$.

Compute $a$ across segments with a difference array over the compressed coordinates. Sweep the segments from top to bottom and update the running overflow carry and filled count in $O(1)$ per segment.

## Why It Works

Suppose a level holds $x$ units after one pour and later receives $y$ more units. The total water it passes downward equals $\max(0, x + y - c)$, regardless of split order.

By induction from level $1$ to level $N$, the final tank overflow and filled count depend only on each level's total added water $a_i$.

For a uniform segment of length $L$ with incoming overflow `carry`, capacity `capVal`, and added water `addedWater`, two cases cover every transition:

- When `addedWater >= capVal`, every level fills completely. The filled count grows by $L$, and `carry` increases by $L \cdot (\text{addedWater} - \text{capVal})$.
- When `addedWater < capVal`, each level absorbs deficit $d = \text{capVal} - \text{addedWater}$. At most $q = \lfloor \text{carry} / d \rfloor$ levels fill before overflow drops to zero.

If $q \ge L$, all $L$ levels fill and `carry` decreases by $L \cdot d$. Otherwise, $q$ levels fill and `carry` becomes zero.

All coordinates fit in `uint32`. Total water never exceeds $2 \times 10^{18}$, which fits comfortably in `uint64` (up to $1.84 \times 10^{19}$).

## Code

The solver sorts compressed coordinates with a four-pass byte radix sort for deterministic linear time without recursion:

```nim
proc radixSort(arr: var seq[uint32]; scratch: var seq[uint32]; count: int) =
  if count <= 1:
    return
  if scratch.len < count:
    scratch.setLen(count)
  var counts: array[256, int]
  for shiftIdx in 0 .. 3:
    let shift = shiftIdx * 8
    for i in 0 .. 255:
      counts[i] = 0
    for i in 0 ..< count:
      let bucket = int((arr[i] shr shift) and 255'u32)
      inc counts[bucket]
    var sum = 0
    for i in 0 .. 255:
      let c = counts[i]
      counts[i] = sum
      sum += c
    for i in 0 ..< count:
      let val = arr[i]
      let bucket = int((val shr shift) and 255'u32)
      scratch[counts[bucket]] = val
      inc counts[bucket]
    swap(arr, scratch)
```

After updating the difference array with binary search, the main sweep advances through each uniform segment in constant time:

```nim
  var addedWater: int64 = 0'i64
  var carry: uint64 = 0'u64
  var filled: uint64 = 0'u64
  var blkIdx = 0
  for segIdx in 0 ..< uniqCount - 1:
    addedWater += diffArr[segIdx]
    let segLeft = coords[segIdx]
    let segRight = coords[segIdx + 1]
    while blkIdx < validBlocks and blockEnd[blkIdx] <= segLeft:
      inc blkIdx
    if blkIdx >= validBlocks:
      break
    let segLen = uint64(segRight - segLeft)
    let capVal = blockCap[blkIdx]
    if addedWater >= capVal:
      filled += segLen
      carry += segLen * uint64(addedWater - capVal)
    else:
      let deficit = uint64(capVal - addedWater)
      let canFill = carry div deficit
      if canFill >= segLen:
        filled += segLen
        carry -= segLen * deficit
      else:
        filled += canFill
        carry = 0'u64
```

## Complexity

The table summarizes the time and space costs per test case for $P \le K + 2M + 1$ compressed coordinates.

| Phase | Time | Space |
| --- | --- | --- |
| Read blocks and pours | $O(K + M)$ | $O(K + M)$ |
| Radix sort and dedup | $O(P)$ | $O(P)$ |
| Difference array build | $O(M \log P)$ | $O(P)$ |
| Segment sweep | $O(P)$ | $O(1)$ |

With $T \le 10$, $K \le 2000$, and $M \le 10^4$, the arrays stay under 1 MB and reuse buffers across test cases.
