# HORRIBLE — Horrible Queries (SPOJ)

<https://www.spoj.com/problems/HORRIBLE/>

## Problem

Maintain an array of `N` zeros under `C` commands that either add `v` to every slot in `[p, q]` or print the sum of slots in `[p, q]`.

Input starts with test count `T`, then each case gives `N` and `C` followed by `C` lines of `0 p q v` (range add) or `1 p q` (range sum). Output prints one integer sum per `1 p q` query.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| array size `N` | `1 <= N <= 100 000` |
| commands `C` | `1 <= C <= 100 000` |
| add value `v` | `1 <= v <= 10^7` |
| sum range | fits in signed 64-bit `int64` |
| judge limits | 2.329 s, 1536 MB |

Two Fenwick trees track every prefix sum as a linear function without recursion.

Sample in, sample out:

```
1
8 6
0 2 4 26
0 4 8 80
0 4 5 20
1 8 8
0 5 7 14
1 4 8
```

```
80
508
```

## Idea

Express the prefix sum as `slope * x - offset` and update those two coefficients at range endpoints, like tracking a ramp by marking only where its tilt starts and ends.

The algorithm uses two 64-bit Fenwick trees (arrays that maintain prefix sums in `log N` bitwise steps). Each update or query touches at most `17` tree slots per tree.

Looping over every index from `p` to `q` costs `O(N * C)` operations and times out at `10^10` steps.

## Why It Works

Two facts explain the two Fenwick trees.

1. Adding `delta` across `[leftIdx, rightIdx]` raises `prefixSum(pos)` by `delta * pos - delta * (leftIdx - 1)` inside `[leftIdx, rightIdx]` and by `delta * (rightIdx - leftIdx + 1)` beyond `rightIdx`.
2. Storing `delta` increments in `treeSlope` and `delta * (start - 1)` increments in `treeConst` makes `prefixSum(pos) = query(treeSlope, pos) * pos - query(treeConst, pos)` exact everywhere.

This table lists the four point updates for one range add `[leftIdx, rightIdx]`.

| tree | index | change |
|---|---|---|
| `treeSlope` | `leftIdx` | `+delta` |
| `treeSlope` | `rightIdx + 1` | `-delta` |
| `treeConst` | `leftIdx` | `+delta * (leftIdx - 1)` |
| `treeConst` | `rightIdx + 1` | `-delta * rightIdx` |

Check the sample after adding `26` on `[2, 4]`:

```
pos = 1: slope =  0, const =  0  -> 0*1 -   0 =  0
pos = 3: slope = 26, const = 26  -> 26*3 - 26 = 52  (slots 2 and 3)
pos = 6: slope =  0, const = -78 -> 0*6 - (-78) = 78 (slots 2, 3, 4)
```

Sizing both trees to `arraySize + 2` leaves room for the `rightIdx + 1` cancellation point when `rightIdx == arraySize`, and reusing both sequences avoids per-case allocation.

## Code

**Fenwick primitives.** Low-bit jumps (`pos and (-pos)`) walk up for updates and down for prefix sums.

```nim
proc addTree(tree: var seq[int64], limit, startPos: int, delta: int64) =
  var pos = startPos
  while pos <= limit:
    tree[pos] = tree[pos] + delta
    pos = pos + (pos and (-pos))

proc prefixTree(tree: seq[int64], startPos: int): int64 =
  var pos = startPos
  var total = 0'i64
  while pos > 0:
    total = total + tree[pos]
    pos = pos - (pos and (-pos))
  return total
```

Each call loops at most `floor(log2(limit)) + 1` times with zero recursion.

**Range operations.** Four point updates apply a range add, and two prefix reads evaluate `[leftIdx, rightIdx]`.

```nim
proc rangeAdd(treeSlope, treeConst: var seq[int64], limit, leftIdx, rightIdx: int, delta: int64) =
  addTree(treeSlope, limit, leftIdx, delta)
  addTree(treeSlope, limit, rightIdx + 1, -delta)
  addTree(treeConst, limit, leftIdx, delta * int64(leftIdx - 1))
  addTree(treeConst, limit, rightIdx + 1, -delta * int64(rightIdx))

proc prefixSum(treeSlope, treeConst: seq[int64], pos: int): int64 =
  return prefixTree(treeSlope, pos) * int64(pos) - prefixTree(treeConst, pos)
```

Casting `leftIdx - 1`, `rightIdx`, and `pos` to `int64` prevents 32-bit overflow when `delta * pos` reaches `10^12`.

**Driver.** Both trees reset in place per test case, and query answers flush in 128 KiB blocks.

```nim
  treeSlope.setLen(arraySize + 2)
  treeConst.setLen(arraySize + 2)
  for idx in 0 .. arraySize + 1:
    treeSlope[idx] = 0'i64
    treeConst[idx] = 0'i64
  for _ in 1 .. commandCount:
    let kind = nextInt(inputData, scanPos)
    let leftIdx = nextInt(inputData, scanPos)
    let rightIdx = nextInt(inputData, scanPos)
    if kind == 0:
      let delta = int64(nextInt(inputData, scanPos))
      rangeAdd(treeSlope, treeConst, arraySize, leftIdx, rightIdx, delta)
    else:
      let answer = prefixSum(treeSlope, treeConst, rightIdx) - prefixSum(treeSlope, treeConst, leftIdx - 1)
      outputBuffer.add $answer
      outputBuffer.add "\n"
```

One flat pass clears `arraySize + 2` entries instead of allocating `4 * arraySize` segment-tree nodes.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| case setup | `O(N)` array clear | `2 * (N + 2)` `int64` entries |
| each command | `O(log N)` iterative tree walks | constant |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O((N + C) log N)` per case |
| space | `O(N + input bytes)` |

Naive range simulation costs `O(N * C)` per case, while dual Fenwick trees settle every update and query in `O(log N)`.
