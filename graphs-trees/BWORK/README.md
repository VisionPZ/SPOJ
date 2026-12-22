# BWORK — Boring Homework (SPOJ)

<https://www.spoj.com/problems/BWORK/>

## Problem

You insert a permutation of `1` through `N` into a binary search tree in the given order. Print the ASCII drawing of that tree for each test case.

The input starts with `T`. Each of the next `T` lines gives `N` followed by a permutation of `1` to `N`.

For each case, print `Case #i:` on the first line. Then print the tree drawing with no trailing spaces on any line.

| Item | Bound |
|---|---|
| Test cases | `T <= 2500` |
| Nodes per tree | `1 <= N < 80` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Worst-case output can reach about `20 MB`, so buffered output and exact row lengths drive the design.

The sample input:

```
3
3 3 1 2
6 4 5 6 1 3 2
5 3 4 5 2 1
```

The sample output:

```
Case #1:
+-o
|
o+
 |
 o
Case #2:
+--o+
|   |
o-+ o+
  |  |
 +o  o
 |
 o
Case #3:
 +o+
 | |
+o o+
|   |
o   o
```

## Idea

Think of each integer key as a reserved parking spot along a single street from column `0` to column `N - 1`. Because keys are a permutation of `1..N`, node `k` always sits in column `k - 1`.

Rebuilding the tree in reverse insertion order finds each parent in constant time using a doubly linked list. Removing a node leaves its closest smaller and larger neighbors that arrived earlier.

The later-arriving neighbor is the parent. Once every parent is known, a forward pass sets every depth, and a single pass draws directly into the output buffer.

A naive repeated tree insert takes quadratic time on sorted chains. The reverse unlink builds the same tree in linear time per test case.

## Why It Works

1. Keys are `1..N`, so column `k - 1` keeps every left subtree strictly left of its parent and every right subtree strictly right.
2. No two nodes share a column, so vertical bars on odd rows never collide.
3. Nodes at the same depth root disjoint key intervals, so horizontal connectors on even rows never overlap.
4. When unlinking `key` in reverse insertion order, its list neighbors `pred` and `succ` are the tightest earlier keys on either side.
5. One of `pred` and `succ` is an ancestor of the other, so the one with larger `insertPos` holds the empty child slot for `key`.
6. Because `insertPos[parent] < insertPos[child]`, a forward pass over `perm` sets `depth[child] = depth[parent] + 1` without recursion.
7. Knowing `rowLen[r]` upfront allocates each line exact width inside `outBuffer`, preventing trailing spaces without a backward trim scan.

This table defines the main terms used in the solution.

| Term | Meaning |
|---|---|
| `insertPos[k]` | One-based arrival index of key `k`, with `0` for sentinels |
| `prevKey[k]`, `nextKey[k]` | Adjacent surviving keys in the doubly linked list |
| `parentKey[k]` | Parent node attached when `k` is unlinked |
| `rowLen[r]` | Exact visible width of output row `r` |
| `rowStart[r]` | Byte offset of output row `r` inside `outBuffer` |

Each node owns one unique column and connects only inside its own subtree span.

Worked trace from `python3 gen.py --trace` on the first sample case:

```
perm = [3, 1, 2]
unlink key=2: pred=1 (pos 2), succ=3 (pos 1) -> right child of 1
unlink key=1: pred=0 (pos 0), succ=3 (pos 1) -> left child of 3
depths = 1:1, 2:2, 3:0
rendered grid:
+-o
|
o+
 |
 o
```

The reverse unlink recovers both parent links, computes all three depths, and produces the exact sample drawing.

## Code

**Reverse-unlink BST construction.** This block links every non-root key to its parent in linear time.

```nim
    var idx = nodeCount - 1
    while idx >= 1:
      let key = perm[idx]
      let pred = prevKey[key]
      let succ = nextKey[key]
      nextKey[pred] = succ
      prevKey[succ] = pred
      if insertPos[pred] > insertPos[succ]:
        parentKey[key] = pred
        rightChild[pred] = key
      else:
        parentKey[key] = succ
        leftChild[succ] = key
      dec idx
```

The loop runs `nodeCount - 1` times and skips the root at index `0`. Sentinel slots `0` and `nodeCount + 1` hold `insertPos = 0` so edge keys avoid special branches.

**Exact row widths and direct drawing.** This block computes trailing-space-free widths and stamps characters into `outBuffer`.

```nim
    for row in 0 .. maxRow:
      rowStart[row] = outLen
      let width = rowLen[row]
      for col in 0 ..< width:
        outBuffer[outLen + col] = ' '
      outBuffer[outLen + width] = '\n'
      outLen = outLen + width + 1

    for key in 1 .. nodeCount:
      let row = depth[key] * 2
      let base = rowStart[row]
      let col = key - 1
      outBuffer[base + col] = 'o'
      let lc = leftChild[key]
      if lc != 0:
        let leftCol = lc - 1
        outBuffer[base + leftCol] = '+'
        for mid in (leftCol + 1) ..< col:
          outBuffer[base + mid] = '-'
        outBuffer[rowStart[row + 1] + leftCol] = '|'
      let rc = rightChild[key]
      if rc != 0:
        let rightCol = rc - 1
        outBuffer[base + rightCol] = '+'
        for mid in (col + 1) ..< rightCol:
          outBuffer[base + mid] = '-'
        outBuffer[rowStart[row + 1] + rightCol] = '|'
```

Writing straight into `outBuffer` skips a separate 2D grid copy. Checking `outLen >= flushThreshold` before each case keeps at least `16384` bytes free, above the worst single-case output.

## Complexity

The cost breaks down across input parsing, tree reconstruction, drawing, and buffered output.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Input buffer size |
| Reverse-unlink tree | `O(N)` per case | `O(N)` fixed arrays |
| Row widths and draw | `O(output bytes)` per case | `O(N)` row metadata |
| Output flush | One write per `256 KiB` block | `272 KiB` output buffer |

Every byte of output is written once as spaces and overwritten at most once by a glyph.

| Measure | Big O |
|---|---|
| Time | `O(total input + total output)` |
| Space | `O(total input + N)` |

A naive insertion and full-grid scan takes `O(T * N^2)` work even on small trees. The reverse unlink and exact row widths match the theoretical output lower bound.
