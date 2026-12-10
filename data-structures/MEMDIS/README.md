# MEMDIS — Memory Distribution (SPOJ)

<https://www.spoj.com/problems/MEMDIS/>

## Problem

Simulate a memory allocator over N cells addressed from 0. Programs arrive at time X requesting M contiguous cells for P time units. A program gets the free block with the smallest start address that fits; if none fits it waits in a FIFO queue, and queued programs start as soon as memory is released, head first. Output the time the last program finishes and the number of programs that ever waited.

Input is ten cases, each N followed by `X M P` lines ending in `0 0 0`.

| item | bound |
|---|---|
| cases | ten |
| programs per case | fewer than 10000 |
| values | below 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10
1 3 10
2 4 3
3 4 4
4 1 4
5 3 4
0 0 0
```

Output:

```
12
2
```

## Idea

Keep free blocks in a treap ordered by start address, where each subtree stores its maximum block length. The first-fit query descends to the leftmost block whose length is at least M. Programs currently running sit in a release heap ordered by finish time, and waiting programs sit in a FIFO vector.

At each event time, release every finished program (merging adjacent free blocks), serve the queue head while it fits, then admit new programs in input order.

## Why It Works

1. The treap's subtree maximum lets the query skip whole subtrees that cannot fit, so it finds the smallest start address that fits.
2. Releasing at time t frees cells exactly when the running interval `[T, T+P)` ends, before programs applying at t are considered.
3. Merging adjacent free blocks keeps the block list canonical, so first-fit never misses a larger combined block.
4. FIFO service after every release matches rule (B), and only the head is ever served.
5. Every program is eventually allocated, so the last release time is the answer, and each enqueue is counted once.

| term | meaning |
|---|---|
| treap node | one free block `(start, length)` |
| `subtreeMax` | maximum length in a subtree, for first-fit |
| release heap | running programs by finish time |
| waiting | FIFO of queued programs |

## Code

**First-fit.** Descend left while the left subtree can fit, else take this block, else go right.

```cpp
static int leftmostFitting(int node, int cells) {
  if (!node || subtreeMax[node] < cells) return 0;
  if (leftNode[node] && subtreeMax[leftNode[node]] >= cells) {
    return leftmostFitting(leftNode[node], cells);
  }
  if (blockLength[node] >= cells) return node;
  return leftmostFitting(rightNode[node], cells);
}
```

**Releasing and merging.** The freed block joins its neighbours when they touch.

```cpp
static void releaseBlock(int address, int cells) {
  const int before = floorBlock(root, address, 0);
  const int after = ceilBlock(root, address, 0);
  if (before && startKey[before] + blockLength[before] == address) {
    address = startKey[before];
    cells += blockLength[before];
    eraseBlock(startKey[before]);
  }
  if (after && address + cells == startKey[after]) {
    cells += blockLength[after];
    eraseBlock(startKey[after]);
  }
  insertBlock(address, cells);
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one allocation or release | O(log n) expected | O(1) |
| one case | O(k log k) | O(k) |

| measure | Big O |
|---|---|
| time | O(k log k) expected per case, k programs |
| space | O(k) |

The heap adds another O(log k) per release, and the queue is served in total O(k) steps.
