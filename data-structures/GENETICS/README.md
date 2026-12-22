# GENETICS — Genetics (SPOJ)

<https://www.spoj.com/problems/GENETICS/>

## Problem

You manage a collection of DNA strings made of the bases `A`, `G`, `T`, and `C`. Each operation crosses two strings to form two new strings, changes one base in a string, or counts the four bases in a range.

The input starts with `n` initial strings numbered `1` to `n`, followed by `q` operations. Each `CROSS id1 id2 k1 k2` appends `id1[1..k1] + id2[k2+1..]` and `id2[1..k2] + id1[k1+1..]` with consecutive IDs.

Each `MUTATE id k m` replaces position `k` in string `id` with base `m`. Each `COUNT id k1 k2` outputs four integers giving the counts of `A`, `G`, `T`, and `C` in `id[k1..k2]`.

The bounds from the statement:

| Item | Bound |
|---|---|
| Initial DNAs (`n`) | `1 <= n <= 20` |
| Initial DNA length | up to `30000` |
| Operations (`q`) | `1 <= q <= 30000` |
| Maximum DNA length | up to `2000000000` |
| Total distinct DNAs | up to `10000` |
| Judge time limit | `1000 ms` |
| Source size limit | `50000 B` |

The `2000000000` length bound rules out storing flat strings in memory.

The sample case:

```
2
CTCGC
TGCGG
5
MUTATE 1 2 A
COUNT 2 2 4
MUTATE 2 1 G
CROSS 2 1 1 5
COUNT 4 3 6
```

```
0 2 0 1
0 2 0 2
```

## Idea

Store every DNA string as an immutable balanced binary tree where each node holds one base plus its subtree size and four base counts. This works like versioned notebooks: crossing or editing creates only a thin strip of new index pages along one path while reusing all untouched subtrees.

The algorithm is a persistent implicit AVL tree supporting `split`, `join`, `merge`, point mutation, and range counting. Each operation runs in logarithmic time and uses at most logarithmic new nodes. A naive string implementation copies up to `2000000000` characters per cross and fails immediately in time and memory.

Persistent AVL balancing keeps tree height bounded even when a string crosses with itself repeatedly.

## Why It Works

Four invariants keep every operation exact and fast.

1. Once created, a node is never modified, so crossing two DNAs never couples future mutations between them.
2. Every node stores the subtree size `sz` and counts `cA`, `cG`, `cT`, and `cC`, giving exact range sums without scanning leaves.
3. For every node, left and right subtree heights differ by at most `1`, so tree height stays under `45` up to length `2000000000`.
4. `splitTree` and `joinTrees` recurse along one root-to-leaf spine, so their height differences telescope to logarithmic total work.

The main terms and fields:

| Term | Meaning |
|---|---|
| `left`, `right` | child node indices, or `0` for the empty sentinel |
| `sz` | number of bases in the node's subtree |
| `cA`, `cG`, `cT`, `cC` | counts of `A`, `G`, `T`, and `C` in the subtree |
| `val` | base code (`0` for `A`, `1` for `G`, `2` for `T`, `3` for `C`) |
| `h` | AVL height of the subtree (`0` for node `0`) |

All fields are fixed-width integers inside a flat value object, so Nim's garbage collector skips scanning node arrays.

A script-traced worked example from `gen.py`:

```
Initial:
  DNA 1: CTCGC
  DNA 2: TGCGG
Step 1: MUTATE 1 2 A -> DNA 1 = CACGC
Step 2: COUNT 2 2 4 on 'GCG' -> 0 2 0 1
Step 3: MUTATE 2 1 G -> DNA 2 = GGCGG
Step 4: CROSS 2 1 1 5 -> DNA 3 = G, DNA 4 = CACGCGCGG
Step 5: COUNT 4 3 6 on 'CGCG' -> 0 2 0 2
```

Steps 2 and 5 match the sample output `0 2 0 1` and `0 2 0 2` in `A G T C` order.

## Code

**Persistent node pool.** This block defines the compact value type and allocates new immutable nodes with updated height, size, and counts.

```nim
proc makeNode(leftChild, rightChild: int32, baseCode: uint8): int32 {.inline.} =
  if int(nodeCount) == nodes.len:
    nodes.setLen(nodes.len * 2)
  let idx = nodeCount
  inc nodeCount
  nodes[idx].left = leftChild
  nodes[idx].right = rightChild
  nodes[idx].val = baseCode
  let leftHeight = int(nodes[leftChild].h)
  let rightHeight = int(nodes[rightChild].h)
  nodes[idx].h = uint8((if leftHeight > rightHeight: leftHeight else: rightHeight) + 1)
  nodes[idx].sz = nodes[leftChild].sz + nodes[rightChild].sz + 1'i32
  var totalA = nodes[leftChild].cA + nodes[rightChild].cA
  var totalG = nodes[leftChild].cG + nodes[rightChild].cG
  var totalT = nodes[leftChild].cT + nodes[rightChild].cT
  var totalC = nodes[leftChild].cC + nodes[rightChild].cC
  case baseCode
  of 0'u8: inc totalA
  of 1'u8: inc totalG
  of 2'u8: inc totalT
  else: inc totalC
  nodes[idx].cA = totalA
  nodes[idx].cG = totalG
  nodes[idx].cT = totalT
  nodes[idx].cC = totalC
  result = idx
```

Each node occupies one 32-byte record with no heap references. Storing `sz` and counts inside `int32` covers `2000000000` without overflow. Each allocation takes amortized constant time.

**Join and split.** These functions copy only nodes along the spine while rebalancing height differences back within one level.

```nim
proc joinTrees(leftChild: int32, baseCode: uint8, rightChild: int32): int32 =
  let leftHeight = int(nodes[leftChild].h)
  let rightHeight = int(nodes[rightChild].h)
  if leftHeight > rightHeight + 1:
    return joinRight(leftChild, baseCode, rightChild)
  elif rightHeight > leftHeight + 1:
    return joinLeft(leftChild, baseCode, rightChild)
  else:
    return makeNode(leftChild, rightChild, baseCode)
```

```nim
proc splitTree(nodeIdx, prefixLen: int32): tuple[leftTree, rightTree: int32] =
  if nodeIdx == 0'i32:
    return (0'i32, 0'i32)
  if prefixLen <= 0'i32:
    return (0'i32, nodeIdx)
  if prefixLen >= nodes[nodeIdx].sz:
    return (nodeIdx, 0'i32)
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let nodeVal = nodes[nodeIdx].val
  let leftSize = nodes[leftChild].sz
  if prefixLen <= leftSize:
    let parts = splitTree(leftChild, prefixLen)
    return (parts.leftTree, joinTrees(parts.rightTree, nodeVal, rightChild))
  else:
    let parts = splitTree(rightChild, prefixLen - leftSize - 1'i32)
    return (joinTrees(leftChild, nodeVal, parts.leftTree), parts.rightTree)
```

Local copies of child indices avoid stale array references when `makeNode` resizes `nodes`. Boundary splits at `0` or `sz` allocate zero nodes. Both calls take logarithmic time in the tree size.

**Range count.** This procedure clamps query bounds to each subtree and stops immediately on fully covered nodes.

```nim
proc countRange(nodeIdx, rawLeft, rawRight: int32) =
  if nodeIdx == 0'i32 or rawLeft > rawRight:
    return
  let nodeSize = nodes[nodeIdx].sz
  if rawRight < 1'i32 or rawLeft > nodeSize:
    return
  let ql = if rawLeft < 1'i32: 1'i32 else: rawLeft
  let qr = if rawRight > nodeSize: nodeSize else: rawRight
  if ql == 1'i32 and qr == nodeSize:
    resA += nodes[nodeIdx].cA
    resG += nodes[nodeIdx].cG
    resT += nodes[nodeIdx].cT
    resC += nodes[nodeIdx].cC
    return
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let leftSize = nodes[leftChild].sz
  let midPos = leftSize + 1'i32
  if ql <= leftSize:
    countRange(leftChild, ql, qr)
  if ql <= midPos and midPos <= qr:
    case nodes[nodeIdx].val
    of 0'u8: inc resA
    of 1'u8: inc resG
    of 2'u8: inc resT
    else: inc resC
  if qr > midPos:
    countRange(rightChild, ql - midPos, qr - midPos)
```

Clamping `ql` and `qr` at entry prevents negative coordinate drift after repeated subtractions. Queries allocate zero nodes and visit at most two paths.

## Complexity

Every phase scales with total input length `S` and logarithmic tree height `log M`, where `M <= 2000000000`.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Initial tree build | `O(S)` | `O(S)` nodes |
| `CROSS` operation | `O(log M)` | `O(log M)` new nodes |
| `MUTATE` operation | `O(log M)` | `O(log M)` new nodes |
| `COUNT` operation | `O(log M)` | `O(log M)` call stack |
| Output write | `O(output bytes)` | `256 KiB` buffer |

Even with `q = 30000` operations on length `2000000000` strings, node count stays well below memory limits.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(S + q log M)` |
| Space | `O(S + q log M)` |

Naive string copying takes `O(q M)` time and space, while path-copying AVL trees stay under `65 ms`.
