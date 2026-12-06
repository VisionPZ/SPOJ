# GSS1 — Can you answer these queries I (SPOJ)

<https://www.spoj.com/problems/GSS1/>

## Problem

Given an array `A[1 .. N]` of `N` integers and `M` range queries `(x, y)`, output the maximum non-empty contiguous subarray sum inside each interval `A[x .. y]`.

Input starts with `N`, then `N` integers, then `M`, then `M` pairs `(x, y)`. Output prints one integer per line.

| item | bound |
|---|---|
| array size `N` | `1 <= N <= 50000` |
| element values | `|A[i]| <= 15007` |
| source limit | `5000B` |
| judge limit | 1000 ms, 1536 MB |

Running Kadane's scan independently per query takes `O(N * M)` time and exceeds the one-second limit.

```
Input:
3
-1 2 3
1
1 2

Output:
2
```

Inside `[-1, 2]`, the largest non-empty contiguous sum is `2` (the single element).

## Idea

Store four summary numbers for each segment-tree block (`SegNode`): `total`, `pref` (largest prefix sum), `suff` (largest suffix sum), and `best` (largest subarray sum). Merging two adjacent blocks checks whether the best subarray crosses the boundary via `leftNode.suff + rightNode.pref`, like recording a company's best quarterly profit, its strongest opening streak, its strongest closing streak, and its strongest overall streak.

An iterative bottom-up (non-recursive) segment tree builds in `O(N)` time and answers each range query in `O(log N)` steps. A linear scan per query would take `O(N)` and fail when `M` is large.

## Why It Works

1. Any non-empty contiguous subarray inside `leftNode` + `rightNode` lies entirely in `leftNode`, entirely in `rightNode`, or crosses the boundary.
2. The best crossing sum equals the largest suffix of `leftNode` plus the largest prefix of `rightNode`.
3. The combined `pref` equals `max(leftNode.pref, leftNode.total + rightNode.pref)`. The combined `suff` updates symmetrically from the right.
4. Two separate accumulators (`leftAcc`, `rightAcc`) preserve left-to-right merge order without needing a special identity value.

| term | meaning |
|---|---|
| `SegNode` | struct with `total`, `pref`, `suff`, `best` |
| `combine` | merges two adjacent `SegNode` summaries in `O(1)` |
| `treeBase` | power-of-two leaf offset inside `tree` |
| `leftAcc` | merged summary from left boundary segments |
| `rightAcc` | merged summary from right boundary segments |

Worked trace on `[-1, 2, 3]` for query `(1, 2)`: left leaf `(-1)` merges with leaf `(2)`. The result holds `total = 1`, `pref = 1`, `suff = 2`, and `best = 2`.

## Code

**Summary combiner.** `combine` computes the four invariants when gluing a left interval onto a right interval.

```cpp
static SegNode combine(const SegNode& leftNode, const SegNode& rightNode) {
  SegNode result;
  result.total = leftNode.total + rightNode.total;
  int64_t prefCand = leftNode.total + rightNode.pref;
  result.pref = leftNode.pref > prefCand ? leftNode.pref : prefCand;
  int64_t suffCand = rightNode.total + leftNode.suff;
  result.suff = rightNode.suff > suffCand ? rightNode.suff : suffCand;
  int64_t maxEnds = leftNode.best > rightNode.best ? leftNode.best : rightNode.best;
  int64_t crossVal = leftNode.suff + rightNode.pref;
  result.best = maxEnds > crossVal ? maxEnds : crossVal;
  return result;
}
```

**Iterative range query.** `main` walks inward from leaf boundaries toward the root, merging left-side and right-side segments separately.

```cpp
    while (leftPos <= rightPos) {
      if (leftPos & 1) {
        if (!hasLeft) {
          leftAcc = tree[leftPos];
          hasLeft = true;
        } else {
          leftAcc = combine(leftAcc, tree[leftPos]);
        }
        leftPos++;
      }
      if (!(rightPos & 1)) {
        if (!hasRight) {
          rightAcc = tree[rightPos];
          hasRight = true;
        } else {
          rightAcc = combine(tree[rightPos], rightAcc);
        }
        rightPos--;
      }
      leftPos >>= 1;
      rightPos >>= 1;
    }
```

## Complexity

| metric | cost |
|---|---|
| time | O(N + M log N) |
| space | O(N) |

Building the tree visits each node once. Each query visits at most `2 * ceil(log2 N)` nodes. A naive per-query Kadane scan costs O(N) per query and would reach O(N * M) total.