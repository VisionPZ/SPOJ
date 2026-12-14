# TREEGAME - Tree Game (SPOJ)

<https://www.spoj.com/problems/TREEGAME/>

## Problem

A complete binary tree of depth h has 2^h leaves; every internal node is a NAND of its children (0 only when both children are 1). The computer asks for leaves in a given order, we answer 0 or 1, and it must not be able to deduce the root value before the last leaf is asked. Print the answers to all queries except the last one, answering each query optimally without using knowledge of the next query.

| item | bound |
|---|---|
| h | 1 to 15 |
| leaves | 2^h |
| query list | a permutation of 1..2^h |

Sample:

```
3
5 2 7 3 1 6 8 4
```

Output:

```
1 1 1 1 0 0 1
```

## Idea

Keep the tree's knowledge state: a node is known 0 when both children are known 1, known 1 when some child is known 0, and unresolved otherwise. The worst-case number of questions still needed equals the number of unasked leaves that are still relevant, i.e. unknown leaves inside the unresolved part of the tree. Answering a leaf 0 or 1 updates the path to the root, and the optimal answer is the one that leaves the larger relevant count.

## Why It Works

1. A query only matters while its leaf can flip the root; the relevant count is exactly the number of still-decisive leaves.
2. For a read-once NAND formula the adversary can always force every relevant leaf to be queried, so that count is the game value.
3. Answering optimally keeps the count at `2^h - i` after i questions, so it never reaches 0 before the last leaf and the computer must ask all leaves.
4. The last leaf resolves the root, which is why its answer is not printed.

## Code

```cpp
static void combine(int leftStatus, int leftRel, int rightStatus, int rightRel,
                    int &status, int &rel) {
  if (leftStatus == 0 || rightStatus == 0) {
    status = 1;
    rel = 0;
  } else if (leftStatus == 1 && rightStatus == 1) {
    status = 0;
    rel = 0;
  } else {
    status = -1;
    rel = (leftStatus == -1 ? leftRel : 0) + (rightStatus == -1 ? rightRel : 0);
  }
}
```

```cpp
      if (rel[1] > bestRel) {
        bestRel = rel[1];
        bestAnswer = answer;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(h) | O(h) |
| whole game | O(h * 2^h) | O(2^h) |

| measure | Big O |
|---|---|
| time | O(h * 2^h) |
| space | O(2^h) |
