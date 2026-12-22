# SIGNGAME — Red Balls (SPOJ)

<https://www.spoj.com/problems/SIGNGAME/>

## Problem

You receive `T` test cases (`1 <= T < 10`). Each case has `N` balls (`1 <= N < 100000`) and `Q` operations (`1 <= Q < 100000`). Each ball has an integer mass with absolute value strictly below `1000`.

Positive mass marks a red ball, and negative mass marks a green ball.

Each operation has the form `c a b` with `0 <= a <= b < N`. When `c = 0`, you negate every ball mass in `[a, b]`. When `c = 1`, you print the maximum non-empty subarray sum inside `[a, b]`.

If every ball in `[a, b]` is green, the answer is negative.

## Idea

Store each interval in an iterative segment tree of power-of-two size `treeSize >= N`. Each `TreeNode` keeps seven `int32` summaries and one `uint8` lazy flip flag (`flipFlag`). The seven summaries are total sum, maximum prefix, maximum suffix, maximum subarray, minimum prefix, minimum suffix, and minimum subarray.

The table below maps each stored field to its role during merges and sign flips.

| Field | Role | Under Flip |
| :--- | :--- | :--- |
| `totalSum` | Sum of all elements in the node | `-totalSum` |
| `maxPrefix`, `minPrefix` | Best and worst non-empty prefix sums | Swapped and negated |
| `maxSuffix`, `minSuffix` | Best and worst non-empty suffix sums | Swapped and negated |
| `maxSubarray`, `minSubarray` | Best and worst non-empty subarray sums | Swapped and negated |
| `flipFlag` | Pending parity flip for descendants | Toggled with `xor 1` |

Every field fits in `int32` because `99999 * 999 = 99899001` stays below `2^31 - 1`.

Negating an interval commutes with merging two adjacent intervals. A range flip updates only the `O(log N)` covered nodes and pulls ancestors back to the root, applying each ancestor's own `flipFlag`. A range query pushes pending flags down along the two boundary paths, merges covered nodes left-to-right and right-to-left, and returns the maximum non-empty subarray sum.

## Why It Works

For any sequence `A` and its negation `-A`, every non-empty subarray sum negates. Therefore, the maximum subarray sum of `-A` equals the negative of the minimum subarray sum of `A`. The same duality holds for non-empty prefix sums and non-empty suffix sums.

Merging adjacent intervals `L` and `R` produces exact non-empty summaries. A maximum subarray lies inside `L`, lies inside `R`, or combines a suffix of `L` with a prefix of `R`. Minimum summaries follow the symmetric formula.

Every leaf initializes all six extrema and `totalSum` to its mass, so every node always represents a non-empty subrange. When all balls in a query range are green, `maxSubarray` returns the least negative single mass.

Flipping commutes with merging, so `rangeFlip` skips top-down pushes. In `pullAncestors`, combining the two children computes the unflipped parent, and checking `flipFlag` re-applies any pending flip on that parent. Before `rangeQuery` reads covered nodes, `pushAncestors` clears all pending flags strictly above both boundary leaves, so every read node holds exact current stats.

## Code

The node layout packs all seven summaries and the lazy bit into 32 bytes.

```nim
type
  TreeNode = object
    totalSum: int32
    maxPrefix: int32
    maxSuffix: int32
    maxSubarray: int32
    minPrefix: int32
    minSuffix: int32
    minSubarray: int32
    flipFlag: uint8
```

The flip and combine helpers maintain the duality between maximum and minimum non-empty sums.

```nim
proc flipSelf(nodeIndex: int) {.inline.} =
  let oldMaxPrefix = tree[nodeIndex].maxPrefix
  let oldMaxSuffix = tree[nodeIndex].maxSuffix
  let oldMaxSubarray = tree[nodeIndex].maxSubarray
  tree[nodeIndex].totalSum = -tree[nodeIndex].totalSum
  tree[nodeIndex].maxPrefix = -tree[nodeIndex].minPrefix
  tree[nodeIndex].maxSuffix = -tree[nodeIndex].minSuffix
  tree[nodeIndex].maxSubarray = -tree[nodeIndex].minSubarray
  tree[nodeIndex].minPrefix = -oldMaxPrefix
  tree[nodeIndex].minSuffix = -oldMaxSuffix
  tree[nodeIndex].minSubarray = -oldMaxSubarray

proc flipNode(nodeIndex: int) {.inline.} =
  flipSelf(nodeIndex)
  tree[nodeIndex].flipFlag = tree[nodeIndex].flipFlag xor 1'u8

proc combineNode(parentIndex: int) {.inline.} =
  let leftIndex = parentIndex shl 1
  let rightIndex = leftIndex or 1
  let leftSum = tree[leftIndex].totalSum
  let rightSum = tree[rightIndex].totalSum
  let leftMaxPrefix = tree[leftIndex].maxPrefix
  let rightMaxPrefix = tree[rightIndex].maxPrefix
  let leftMaxSuffix = tree[leftIndex].maxSuffix
  let rightMaxSuffix = tree[rightIndex].maxSuffix
  let leftMinPrefix = tree[leftIndex].minPrefix
  let rightMinPrefix = tree[rightIndex].minPrefix
  let leftMinSuffix = tree[leftIndex].minSuffix
  let rightMinSuffix = tree[rightIndex].minSuffix

  tree[parentIndex].totalSum = leftSum + rightSum
  tree[parentIndex].maxPrefix = max(leftMaxPrefix, leftSum + rightMaxPrefix)
  tree[parentIndex].maxSuffix = max(rightMaxSuffix, rightSum + leftMaxSuffix)
  tree[parentIndex].maxSubarray = max(
    max(tree[leftIndex].maxSubarray, tree[rightIndex].maxSubarray),
    leftMaxSuffix + rightMaxPrefix
  )
  tree[parentIndex].minPrefix = min(leftMinPrefix, leftSum + rightMinPrefix)
  tree[parentIndex].minSuffix = min(rightMinSuffix, rightSum + leftMinSuffix)
  tree[parentIndex].minSubarray = min(
    min(tree[leftIndex].minSubarray, tree[rightIndex].minSubarray),
    leftMinSuffix + rightMinPrefix
  )
```

Range flips toggle covered nodes and rebuild ancestors, while range queries push both boundaries and merge left and right accumulators.

```nim
proc pushAncestors(leafIndex: int) {.inline.} =
  for shift in countdown(treeLogSize, 1):
    let ancestor = leafIndex shr shift
    if tree[ancestor].flipFlag != 0'u8:
      let leftChild = ancestor shl 1
      flipNode(leftChild)
      flipNode(leftChild or 1)
      tree[ancestor].flipFlag = 0'u8

proc pullAncestors(leafIndex: int) {.inline.} =
  var current = leafIndex shr 1
  while current > 0:
    combineNode(current)
    if tree[current].flipFlag != 0'u8:
      flipSelf(current)
    current = current shr 1

proc rangeFlip(leftPos, rightPos: int) {.inline.} =
  let leftStart = leftPos + treeSize
  let rightStart = rightPos + treeSize
  var leftIndex = leftStart
  var rightIndex = rightStart
  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      flipNode(leftIndex)
      inc leftIndex
    if (rightIndex and 1) == 0:
      flipNode(rightIndex)
      dec rightIndex
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  pullAncestors(leftStart)
  if rightStart != leftStart:
    pullAncestors(rightStart)
```

```nim
proc rangeQuery(leftPos, rightPos: int): int32 {.inline.} =
  var leftIndex = leftPos + treeSize
  var rightIndex = rightPos + treeSize
  pushAncestors(leftIndex)
  if rightIndex != leftIndex:
    pushAncestors(rightIndex)

  var hasLeft = false
  var hasRight = false
  var leftTotal: int32 = 0
  var leftMaxPref: int32 = 0
  var leftMaxSuf: int32 = 0
  var leftMaxSub: int32 = 0
  var rightTotal: int32 = 0
  var rightMaxPref: int32 = 0
  var rightMaxSuf: int32 = 0
  var rightMaxSub: int32 = 0

  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      let curTotal = tree[leftIndex].totalSum
      let curMaxPref = tree[leftIndex].maxPrefix
      let curMaxSuf = tree[leftIndex].maxSuffix
      let curMaxSub = tree[leftIndex].maxSubarray
      if not hasLeft:
        hasLeft = true
        leftTotal = curTotal
        leftMaxPref = curMaxPref
        leftMaxSuf = curMaxSuf
        leftMaxSub = curMaxSub
      else:
        leftMaxSub = max(max(leftMaxSub, curMaxSub), leftMaxSuf + curMaxPref)
        leftMaxPref = max(leftMaxPref, leftTotal + curMaxPref)
        leftMaxSuf = max(curMaxSuf, curTotal + leftMaxSuf)
        leftTotal = leftTotal + curTotal
      inc leftIndex
    if (rightIndex and 1) == 0:
      let curTotal = tree[rightIndex].totalSum
      let curMaxPref = tree[rightIndex].maxPrefix
      let curMaxSuf = tree[rightIndex].maxSuffix
      let curMaxSub = tree[rightIndex].maxSubarray
      if not hasRight:
        hasRight = true
        rightTotal = curTotal
        rightMaxPref = curMaxPref
        rightMaxSuf = curMaxSuf
        rightMaxSub = curMaxSub
      else:
        rightMaxSub = max(max(curMaxSub, rightMaxSub), curMaxSuf + rightMaxPref)
        rightMaxPref = max(curMaxPref, curTotal + rightMaxPref)
        rightMaxSuf = max(rightMaxSuf, rightTotal + curMaxSuf)
        rightTotal = curTotal + rightTotal
      dec rightIndex
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1

  if not hasLeft:
    return rightMaxSub
  if not hasRight:
    return leftMaxSub
  return max(max(leftMaxSub, rightMaxSub), leftMaxSuf + rightMaxPref)
```

## Complexity

- **Time:** `O(N + Q log N)` per test case. Building the tree visits `2 * treeSize` nodes once, and each flip or query touches `O(log N)` nodes.
- **Space:** `O(N)` using a fixed static buffer of `262144` nodes (about `8 MiB`). Chunked I/O buffers use `512 KiB` total.
