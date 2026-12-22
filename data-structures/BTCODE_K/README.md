# BTCODE_K — Array Sorting (SPOJ)

<https://www.spoj.com/problems/BTCODE_K/>

## Problem

You receive an array `a[0..n-1]` of signed integers and `q` operations of the form `v i j`.
When `v` is `0`, you report whether subarray `a[i..j]` is unsorted (`0`), non-descending (`1`), non-ascending (`2`), or all equal (`3`).
When `v` is nonzero, you replace every `a[k]` in `a[i..j]` with `v - a[k]`.

Constraints allow `1 <= n <= 100000`, `1 <= q <= 100000`, `-5000 <= a[i] <= 5000`, and `-5000 <= v <= 5000`.
The judge limit is 1000 ms and the source cap is 50000 bytes.

## Idea

Store each subarray as a two-bit order mask plus its leftmost and rightmost element values.
Bit `0` (value `1`) marks a non-descending segment, and bit `1` (value `2`) marks a non-ascending segment.

The table below lists all four possible order masks.

| Mask | Binary | Meaning |
| --- | --- | --- |
| `0` | `00` | Unsorted subarray |
| `1` | `01` | Non-descending only |
| `2` | `10` | Non-ascending only |
| `3` | `11` | All elements equal |

This bit encoding turns merging and reflection into constant-time bitwise operations.

Applying `x -> v - x` to a range negates every internal difference `a[k+1] - a[k]`, which swaps bits `0` and `1`.
To handle repeated range updates in `O(log n)` time, attach a lazy affine transform `(flip, offset)` representing `x -> (-1)^flip * x + offset`.
An iterative lazy segment tree supports both range updates and range queries without recursion.

## Why It Works

For any adjacent children `L` and `R`, the combined subarray keeps both order flags only where the boundary respects them.
If `L.rightVal > R.leftVal`, bit `0` clears; if `L.rightVal < R.leftVal`, bit `1` clears.
If `L.rightVal == R.leftVal`, both bits stay intact and the merged mask is `L.mask and R.mask`.

A single leaf always holds `mask = 3` because one element satisfies both order definitions.
When a lazy transform `(flip, offset)` applies to a node, `leftVal` and `rightVal` update immediately and `nodeMask` swaps bits when `flip = 1`.
Composing a new transform `(f2, o2)` onto an existing tag `(f1, o1)` yields `(f1 xor f2, (-1)^f2 * o1 + o2)`.

Pushing strict ancestors of both endpoint leaves before each update or query keeps every queried node current.
Pulling ancestors back up after an update recomputes each parent from its children and reapplies that parent's own lazy tag.
Every update changes `offset` by at most `5000`, so `100000` updates bound `|a[k]|` by `500005000`, well inside `int64`.

## Code

The helper functions below swap order bits, merge adjacent masks across a boundary, and apply or compose affine lazy tags.

```nim
proc swapOrderBits(mask: uint8): uint8 {.inline.} =
  return ((mask and maskNonDesc) shl 1) or ((mask and maskNonAsc) shr 1)

proc combineMask(leftMask: uint8, leftEnd: int64, rightMask: uint8, rightStart: int64): uint8 {.inline.} =
  var combined = leftMask and rightMask
  if leftEnd > rightStart:
    combined = combined and maskNonAsc
  elif leftEnd < rightStart:
    combined = combined and maskNonDesc
  return combined

proc applyTransform(node: int, flip: uint8, offset: int64) {.inline.} =
  if flip != 0'u8:
    leftVal[node] = -leftVal[node] + offset
    rightVal[node] = -rightVal[node] + offset
    nodeMask[node] = swapOrderBits(nodeMask[node])
    lazyFlip[node] = lazyFlip[node] xor 1'u8
    lazyOffset[node] = -lazyOffset[node] + offset
  elif offset != 0'i64:
    leftVal[node] += offset
    rightVal[node] += offset
    lazyOffset[node] += offset
```

The iterative range update pushes endpoint paths, tags the covering nodes, and pulls the endpoint paths back up.

```nim
proc rangeUpdate(leftIdx: int, rightIdx: int, value: int64) =
  let leftLeaf = treeCap + leftIdx
  let rightLeaf = treeCap + rightIdx
  pushAncestors(leftLeaf)
  pushAncestors(rightLeaf)
  var lo = leftLeaf
  var hi = rightLeaf
  while lo <= hi:
    if (lo and 1) == 1:
      applyTransform(lo, 1'u8, value)
      inc lo
    if (hi and 1) == 0:
      applyTransform(hi, 1'u8, value)
      dec hi
    lo = lo shr 1
    hi = hi shr 1
  pullAncestors(leftLeaf)
  pullAncestors(rightLeaf)
```

The range query merges left and right halves in order and exits early when the mask reaches `0`.

```nim
proc rangeQuery(leftIdx: int, rightIdx: int): uint8 =
  if leftIdx == rightIdx:
    return maskBoth
  let leftLeaf = treeCap + leftIdx
  let rightLeaf = treeCap + rightIdx
  pushAncestors(leftLeaf)
  pushAncestors(rightLeaf)
  var hasLeft = false
  var leftMask = maskBoth
  var leftEnd = 0'i64
  var hasRight = false
  var rightMask = maskBoth
  var rightStart = 0'i64
  var lo = leftLeaf
  var hi = rightLeaf
  while lo <= hi:
    if (lo and 1) == 1:
      if not hasLeft:
        hasLeft = true
        leftMask = nodeMask[lo]
        leftEnd = rightVal[lo]
      else:
        leftMask = combineMask(leftMask, leftEnd, nodeMask[lo], leftVal[lo])
        leftEnd = rightVal[lo]
      if leftMask == 0'u8:
        return 0'u8
      inc lo
    if (hi and 1) == 0:
      if not hasRight:
        hasRight = true
        rightMask = nodeMask[hi]
        rightStart = leftVal[hi]
      else:
        rightMask = combineMask(nodeMask[hi], rightVal[hi], rightMask, rightStart)
        rightStart = leftVal[hi]
      if rightMask == 0'u8:
        return 0'u8
      dec hi
    lo = lo shr 1
    hi = hi shr 1
  if not hasLeft:
    return rightMask
  if not hasRight:
    return leftMask
  return combineMask(leftMask, leftEnd, rightMask, rightStart)
```

## Complexity

- **Time:** `O(n + q log n)`. Building the tree takes `O(n)` time, and each update or query visits `O(log n)` nodes.
- **Space:** `O(n)`. The iterative segment tree allocates `2 * treeCap` nodes, where `treeCap` is the smallest power of two at least `n`.
