# QB — Quelling Blade (SPOJ)

<https://www.spoj.com/problems/QB/>

## Problem

You buy weapons to build one final target item (weapon 1) while earning 1 coin per second. Each weapon has a benefit value `B`, a cost `C`, and prerequisite weapons with required counts.

Every purchased weapon stays active and adds its benefit each second until weapon 1 finishes. Each prerequisite copy serves at most one parent purchase, and each weapon type is required by at most one other weapon type. Maximize the sum of active benefits over all seconds before weapon 1 is complete.

Input starts with the test case count `T`. Each case gives `N`, followed by `N` weapon blocks containing `B C`, prerequisite count `P`, and `P` lines of `I A`. For each case, print `Case #k: answer` on its own line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `T` | hundreds (most cases are small) |
| Weapon types `N` | `1 <= N <= 1000` |
| Benefit `B`, cost `C` | `1 <= B, C <= 2^31 - 1` |
| Total weapon copies needed | `< 1,000,000` |
| Answer | fits in signed 64-bit integer |
| Judge limit | 2000 ms, 50000 B source, 1536 MB |

The copy count `< 1,000,000` rules out expanding every copy individually when `T` is large.

The sample case:

```
2
3
1 1
1
2 2
2 1
1
3 1
1 1
0
3
1 1
1
2 2
1 1
1
3 1
2 1
0
```

```
Case #1: 14
Case #2: 17
```

## Idea

Think of buying weapons as scheduling tasks in a line where each task pays a benefit rate while waiting for the finish line. Placing a task earlier earns its benefit during every later task's cost.

Without dependencies, swapping two neighbors prefers the one with the larger `B / C` ratio first. In a dependency tree, every child must finish before its parent.

When a child block has a lower ratio than its parent block, it must wait right behind that parent in reverse order. So the algorithm contracts each minimum-ratio child block directly before its parent block.

A naive algorithm expands all copies into up to 1,000,000 nodes and runs a heap over them. Here, each weapon type sits in only one subtree because every weapon has at most one parent. One compressed min-leftist heap per weapon type runs in `O(N log N)` time and handles any multiplicity `A` in `O(1)` extra work per edge.

Each subtree stays compressed to at most one heap block per weapon type inside it.

## Why It Works

Four invariants make the compressed tree merge exact.

1. **Objective as pairwise sums.** If tasks run in order `x_1, ..., x_M`, task `x_i` earns `B(x_i)` over every later cost `C(x_j)`. The total utility equals the sum of `B(x_i) * C(x_j)` over all `i < j`.
2. **Swap rule for blocks.** Merging two adjacent blocks `X` then `Y` yields combined `(B(X) + B(Y), C(X) + C(Y))`. Putting `X` before `Y` beats `Y` before `X` when `B(X) * C(Y) >= B(Y) * C(X)`.
3. **Irreversible child contraction.** Inside any subtree rooted at `u`, consider the minimum-ratio non-root block `X`. If its ratio is at most its parent block `P`, no outside node can separate `X` from `P`. Contracting `X` directly before `P` preserves optimality and adds `B(X) * C(P)` to the utility.
4. **Identical copy batching.** When `u` requires `A` copies of child `v`, every block in `v`'s reduced heap shares the same ratio across all `A` copies. In optimal order, all `A` copies of each block run consecutively. Scaling each block `(b, c)` by `A` preserves its ratio and adds `A * (A - 1) / 2 * b * c` cross-copy utility.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `copies[u]` | total instances of weapon `u` required by weapon 1 |
| `curBen`, `curCost` | global-scaled benefit and cost sum of `u`'s current block |
| `heapSumBC[v]` | exact 128-bit sum of `b * c` for all blocks inside `v`'s heap |
| `pairs` | `A * (A - 1) / 2`, unordered pairs among `A` copies of child `v` |
| `ratioLessOrEqual` | exact 128-bit check of `benA * costB <= benB * costA` |

Storing every block pre-multiplied by `copies[u]` removes per-element rescaling during heap merges.

A script-traced worked example from `gen.py`:

```
Sample #1:
  node 3 exposes [(1, 1)], internal=0
  node 2 absorbs (1,1) into (2,1): +1
  node 2 exposes [(3, 2)], internal=1
  node 1 scales child 2 block (3,2) x2: +1*3*2 = +6
  root 1 drains (6,4) before (1,1): +6
  => Case #1: 14
Sample #2:
  node 3 exposes [(2, 1)], internal=0
  node 2 exposes [(2, 1), (1, 1)], internal=0
  node 1 scales child 2 block (2,1) x2: +1*2*1 = +2
  node 1 scales child 2 block (1,1) x2: +1*1*1 = +1
  root 1 drains (2,2) before (1,1): +2
  root 1 drains (4,2) before (3,3): +12
  => Case #2: 17
```

Sample #1 merges weapon 3 into weapon 2 first because `1/1 <= 2/1`. Sample #2 keeps them apart because `2/1 > 1/1`, so both copies of weapon 3 run before both copies of weapon 2.

## Code

**Exact 128-bit ratio checks.** Compares two `B / C` ratios without floating-point loss or 64-bit multiplication overflow.

```nim
proc ratioLess(benA, costA, benB, costB: uint64): bool =
  let leftProd = mulU64(benA, costB)
  let rightProd = mulU64(benB, costA)
  if leftProd.hi != rightProd.hi:
    return leftProd.hi < rightProd.hi
  return leftProd.lo < rightProd.lo

proc ratioLessOrEqual(benA, costA, benB, costB: uint64): bool =
  let leftProd = mulU64(benA, costB)
  let rightProd = mulU64(benB, costA)
  if leftProd.hi != rightProd.hi:
    return leftProd.hi < rightProd.hi
  return leftProd.lo <= rightProd.lo
```

Global-scaled `ben` and `cost` values reach about `2.15 * 10^15`. Their products reach `4.6 * 10^30`, which overflows `uint64` but fits inside `U128`.

**Iterative leftist heap merge.** Combines two child block heaps in `O(log N)` worst-case time with zero recursion.

```nim
proc mergeHeaps(firstId, secondId: int): int =
  if firstId == 0:
    return secondId
  if secondId == 0:
    return firstId
  var rootId = firstId
  var otherId = secondId
  if ratioLess(heapBen[otherId], heapCost[otherId], heapBen[rootId], heapCost[rootId]):
    swap(rootId, otherId)
  var stackTop = 0
  while true:
    mergeStack[stackTop] = rootId
    stackTop += 1
    let rightId = heapRight[rootId]
    if rightId == 0:
      heapRight[rootId] = otherId
      break
    if ratioLess(heapBen[otherId], heapCost[otherId], heapBen[rightId], heapCost[rightId]):
      heapRight[rootId] = otherId
      rootId = otherId
      otherId = rightId
    else:
      rootId = rightId
  while stackTop > 0:
    stackTop -= 1
    let nodeId = mergeStack[stackTop]
    let leftId = heapLeft[nodeId]
    let rightId = heapRight[nodeId]
    if heapDist[leftId] < heapDist[rightId]:
      heapLeft[nodeId] = rightId
      heapRight[nodeId] = leftId
    heapDist[nodeId] = heapDist[heapRight[nodeId]] + 1
  return mergeStack[0]
```

Keeping a fixed 128-entry `mergeStack` avoids stack overflow and recursion overhead. Because a leftist heap on at most 1000 nodes has right-spine length at most 10, `stackTop` stays tiny.

**Bottom-up subtree contraction.** Accumulates cross-copy utility, merges child heaps, and absorbs every block with ratio at most the current block.

```nim
      var edgeId = headEdge[weaponId]
      while edgeId != 0:
        let childId = edgeTo[edgeId]
        let amount = edgeAmt[edgeId]
        if amount >= 2'u64:
          let pairs = (amount * (amount - 1'u64)) shr 1
          let childCopies = copies[childId]
          let perCopy = divU128ByU64(divU128ByU64(heapSumBC[childId], childCopies), childCopies)
          totalAnswer += (perCopy.lo * pairs) * myCopies
        combinedHeap = mergeHeaps(combinedHeap, heapRoot[childId])
        addU128(combinedSumBC, heapSumBC[childId])
        edgeId = edgeNext[edgeId]

      if weaponId == 1:
        while combinedHeap != 0:
          let topId = combinedHeap
          combinedHeap = mergeHeaps(heapLeft[topId], heapRight[topId])
          totalAnswer += heapBen[topId] * curCost
          curBen += heapBen[topId]
          curCost += heapCost[topId]
      else:
        while combinedHeap != 0 and ratioLessOrEqual(heapBen[combinedHeap], heapCost[combinedHeap], curBen, curCost):
          let topId = combinedHeap
          combinedHeap = mergeHeaps(heapLeft[topId], heapRight[topId])
          let topBen = heapBen[topId]
          let topCost = heapCost[topId]
          subU128(combinedSumBC, mulU64(topBen, topCost))
          let crossTerm = divU128ByU64(mulU64(topBen, curCost), myCopies)
          totalAnswer += crossTerm.lo
          curBen += topBen
          curCost += topCost
        let selfNode = allocHeapNode(curBen, curCost)
        combinedHeap = mergeHeaps(combinedHeap, selfNode)
        addU128(combinedSumBC, mulU64(curBen, curCost))
        heapRoot[weaponId] = combinedHeap
        heapSumBC[weaponId] = combinedSumBC
```

Each node is allocated and pushed once and popped at most once across the entire case. Dividing `heapSumBC[childId]` by `childCopies` twice recovers the exact per-copy sum before multiplying by `pairs` and `myCopies`. Unreachable weapon types are never placed in `order`, so disconnected cycles or huge counts are ignored.

**Buffered input and output.** Reads all bytes in 256 KB chunks and flushes formatted lines from a reusable 256 KB output buffer.

```nim
proc appendCaseAnswer(caseIndex: int, answer: uint64) =
  outputBuffer.add('C')
  outputBuffer.add('a')
  outputBuffer.add('s')
  outputBuffer.add('e')
  outputBuffer.add(' ')
  outputBuffer.add('#')
  appendUint64(uint64(caseIndex))
  outputBuffer.add(':')
  outputBuffer.add(' ')
  appendUint64(answer)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()
```

Reusing `outputBuffer` with `setLen(0)` prevents per-case heap allocations and avoids slow line-by-line flushes.

## Complexity

Every phase runs in linear or `N log N` time per test case.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Graph build and dedup | `O(N + sum P)` | `O(N + sum P)` |
| Copy-count BFS from 1 | `O(N)` | `O(N)` |
| Leftist heap merges and pops | `O(N log N)` | `O(N)` |
| Output | one write per 256 KB block | 256 KB buffer |

Each reachable weapon creates one heap node, joins at most one parent merge path, and pops at most once.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(N log N + sum P)` |
| Space | `O(N + sum P)` |

Expanding every required copy would take `O(M log M)` time and `O(M)` memory for `M < 1,000,000` per case, which is orders of magnitude slower on large test files.
