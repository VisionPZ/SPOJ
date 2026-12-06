# TREE — Another Counting Problem (SPOJ)

<https://www.spoj.com/problems/TREE/>

## Problem

Count how many strictly n-ary trees exist at a given depth d. A strictly n-ary tree is one where every non-leaf node has exactly n children. The depth is the longest root-to-leaf path. At least one path must reach depth d, and no path may exceed it.

Input: pairs of integers `n` and `d`, one pair per line. End with `0 0`. Output: the same `n` and `d` followed by the count.

| item | bound |
|---|---|
| children per non-leaf n | 0 < n ≤ 32 |
| depth d | 0 ≤ d ≤ 16 |
| answer | at most 200 decimal digits |
| judge limits | 0.5 s, 256 MB |

Sample in, sample out:

```
2 0
2 1
2 2
2 3
3 5
0 0
```

```
2 0 1
2 1 1
2 2 3
2 3 21
3 5 58871587162270592645034001
```

## Idea

Think of building a tree from the root downward one level at a time. At each level a node either stops as a leaf or grows n new children, turning it into a level-(k+1) subtree. The number of trees whose depth is at most d follows a recurrence: depth-0 is one tree (a single leaf); depth-d counts the leaf (depth 0) plus every way to pick n depth-(d-1) subtrees as children. The answer for exact depth d is then depth-d minus depth-(d-1), because we want trees that need all d levels.

This is a straightforward dynamic-programming recurrence that the judge's big-integer library handles directly. A brute-force tree enumeration would explode exponentially.

## Why It Works

1. Let `C_d` be the number of strictly n-ary trees whose depth is at most d. A tree of depth at most d is either a single leaf (depth 0) or a root whose n children are each allowed to reach depth at most d-1. So `C_d = 1 + (C_{d-1})^n`, with `C_0 = 1`.
2. The trees of exact depth d are those in `C_d` that are not already in `C_{d-1}`. So the answer `A_d = C_d - C_{d-1}`, with the convention `C_{-1} = 0` so `A_0 = 1`.

Example for n=2:

| d | C_d (depth ≤ d) | A_d (exact depth d) | how C_d builds |
|---|---|---|---|
| 0 | 1 | 1 | one leaf |
| 1 | 1 + 1² = 2 | 2 − 1 = 1 | leaf, or root with two leaves |
| 2 | 1 + 2² = 5 | 5 − 2 = 3 | leaf, root with 2 leaves, or root with 2 depth-1 trees |
| 3 | 1 + 5² = 26 | 26 − 5 = 21 | leaf plus 25 ways to pick two depth-2 subtrees |

The three trees for n=2, d=2 are: root whose left child has depth 1 (left is a leaf, right is leaf vs not), root whose right child has depth 1, and root where both children have depth 1. These three cases match the sample.

## Code

**Count exact depth.** Compute f[d-1] iteratively, then raise to the n-th power for f[d].

```python
def exact_tree_count(branch_count, target_depth):
    if target_depth == 0:
        return 1
    trees_up_to_prev = 1
    for depth in range(1, target_depth):
        trees_up_to_prev = 1 + trees_up_to_prev ** branch_count
    trees_up_to_target = 1 + trees_up_to_prev ** branch_count
    return trees_up_to_target - trees_up_to_prev
```

The loop builds `C_1, C_2, ..., C_{d-1}` in one variable. One more multiplication gives `C_d`, and the difference is the answer. Python's arbitrary-precision integers make the large exponentiation safe.

**IO loop.** Read once, split, iterate.

```python
    input_bytes = sys.stdin.buffer.read()
    if not input_bytes:
        return
    tokens = input_bytes.split()
    queries = []
    token_index = 0
    while token_index < len(tokens):
        branch_count = int(tokens[token_index])
        tree_depth = int(tokens[token_index + 1])
        token_index += 2
        if branch_count == 0 and tree_depth == 0:
            break
        queries.append((branch_count, tree_depth))
```

Bulk read avoids per-line overhead. The cache stores computed `(n, d)` answers so repeated queries use no extra time.

## Complexity

| phase | time | space |
|---|---|---|
| one recurrence step | O(log answer) big-int multiplication | O(digits) per number |
| per query | O(d) steps | O(digits) for the answer |
| total | O(Q × d × log answer) | O(digits) per cached entry |

| measure | Big O |
|---|---|
| time per query | O(d × M(digits)) where M is multiplication cost |
| space | O(digits) per distinct (n, d) pair |

The answer has at most 200 digits. Multiplying two 200-digit integers uses several hundred machine words and is effectively constant time here. Enumerating all trees of depth d would be impossible even for d=4.