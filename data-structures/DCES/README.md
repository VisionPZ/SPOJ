# DCES — Dynamic Congruence Equation System (SPOJ)

<https://www.spoj.com/problems/DCES/>

## Problem

A system defines $N$ linear equations modulo prime $10007$. Each equation links one variable $x[i]$ to a single parent variable $x[p_i]$ via $x[i] \equiv k_i x[p_i] + b_i \pmod{10007}$.

Queries arrive online in two forms. `A i` asks for $x[i]$ (`-1` when no solution exists, `-2` when multiple solutions exist). `C i k p b` replaces equation $i$ with $x[i] \equiv k x[p] + b \pmod{10007}$.

The table lists the bounds from the statement and judge page.

| Item | Bound |
|---|---|
| Equations ($N$) | $N \le 30{,}000$ |
| Queries ($Q$) | $Q \le 100{,}000$ |
| Modulus ($M$) | $10007$ (prime) |
| Time limit | $100\text{ ms}$ |
| Source cap | $50{,}000\text{ B}$ |

The tight $100\text{ ms}$ limit requires logarithmic updates and queries instead of walking long chains.

Sample input 1:

```
5
2 2 1
2 3 2
2 4 3
2 5 4
2 3 5
5
A 1
A 2
C 5 3 1 1
A 4
A 5
```

Sample output 1:

```
4276
7141
4256
2126
```

Sample input 2:

```
4
0 1 0
1 3 0
1 4 0
1 2 0
6
A 1
A 2
A 3
A 4
C 1 1 1 1
A 1
```

Sample output 2:

```
0
-2
-2
-2
-1
```

## Idea

Think of each equation as a magnifying glass that stretches and shifts a parent number, clipped by a single cut-off on each loop. Every variable points to one parent, so each connected group forms a directed cycle with trees rooted on it. We cut one edge per cycle to get a rooted tree and store that cut edge in `cycleTarget` at the tree root.

A Link-Cut Tree (a dynamic forest of balanced splay trees) maintains the composed linear map $(K, B)$ along any path in amortized $O(\log N)$ time. Walking the whole chain on every query takes $O(NQ)$ time and times out. Cutting one cycle edge lets one dynamic tree answer both modifications and value queries quickly.

## Why It Works

Five facts keep every component valid and every answer exact.

1. Every node has out-degree $1$, so each connected component contains one directed cycle.
2. Cutting one edge `root -> cycleTarget[root]` turns each component into one rooted tree.
3. For a path from `root` to `u`, composing affine functions yields $x[u] = K_u \cdot x[\text{cp}] + B_u \pmod{10007}$ where $\text{cp} = \text{cycleTarget}[\text{root}]$.
4. Querying `cp` itself yields the cycle equation $x[\text{cp}] = K_c \cdot x[\text{cp}] + B_c \pmod{10007}$.
5. When $K_c = 1$, $B_c = 0$ gives `-2` (multiple solutions) and $B_c \neq 0$ gives `-1` (no solution); otherwise $x[\text{cp}] = B_c (1 - K_c)^{-1} \bmod 10007$.

The table defines each term used in the formulas and code.

| Term | Meaning |
|---|---|
| `nodeSlope`, `nodeOffset` | single-equation coefficients $k_i, b_i \bmod 10007$ |
| `pathSlope`, `pathOffset` | composed map over one splay subtree from shallowest to deepest |
| `cycleTarget` | target of the single cut cycle edge stored at a tree root |
| `inverseTable` | precomputed modular inverses modulo prime $10007$ |
| `querySlope`, `queryOffset` | composed map from `cycleTarget[root]` to queried node $u$ |

All arithmetic stays non-negative inside `uint32` because $10006^2 + 10006 < 2^{27}$.

A traced run on Sample 1 produced by `gen.py --trace`:

```
Initial cycle: 3 -> 4 -> 5 -> 3
  after node 5 (x[5] = 2*x[3] + 5): K=2, B=5
  after node 4 (x[4] = 2*x[5] + 4): K=4, B=14
  after node 3 (x[3] = 2*x[4] + 3): K=8, B=31
Cycle equation: x[3] = 8*x[3] + 31 (mod 10007)
  (1 - 8) = 10000 (mod 10007), inv(10000) = 2859
  x[3] = 31 * 2859 mod 10007 = 8573
  x[2] = 2 * 8573 + 2 mod 10007 = 7141
  x[1] = 2 * 7141 + 1 mod 10007 = 4276
```

The cycle equation determines $x[3] = 8573$, and substituting backward produces the sample outputs $x[2] = 7141$ and $x[1] = 4276$.

## Code

**Inverse table.** Precomputes modular inverses for every non-zero residue modulo $10007$.

```nim
proc buildInverseTable() =
  inverseTable[0] = 0
  inverseTable[1] = 1
  for val in 2'u32 ..< modulus:
    let quot = modulus div val
    let rem = modulus - quot * val
    var inv = modulus - (quot * inverseTable[rem]) mod modulus
    if inv == modulus:
      inv = 0
    inverseTable[val] = inv
```

The loop runs $10005$ times. It replaces per-query exponentiation with one array lookup.

**Subtree composition.** Combines left (shallower), self, and right (deeper) affine maps.

```nim
proc pullNode(node: int32) {.inline.} =
  let curPtr = addr nodes[node]
  var curSlope = curPtr.nodeSlope
  var curOffset = curPtr.nodeOffset
  let leftIdx = curPtr.leftChild
  if leftIdx != 0:
    let leftPtr = addr nodes[leftIdx]
    curOffset = (curSlope * leftPtr.pathOffset + curOffset) mod modulus
    curSlope = (curSlope * leftPtr.pathSlope) mod modulus
  let rightIdx = curPtr.rightChild
  if rightIdx != 0:
    let rightPtr = addr nodes[rightIdx]
    let rightSlope = rightPtr.pathSlope
    curOffset = (rightSlope * curOffset + rightPtr.pathOffset) mod modulus
    curSlope = (rightSlope * curSlope) mod modulus
  curPtr.pathSlope = curSlope
  curPtr.pathOffset = curOffset
```

Left applies first because deeper nodes depend on shallower nodes. `uint32` arithmetic never overflows modulo $10007$, and cost is $O(1)$.

**Query evaluation.** Exposes the queried node and its cycle target to solve the component.

```nim
proc queryNode(node: int32): int32 =
  accessNode(node)
  splayNode(node)
  let querySlope = nodes[node].pathSlope
  let queryOffset = nodes[node].pathOffset
  var rootNode = node
  while nodes[rootNode].leftChild != 0:
    rootNode = nodes[rootNode].leftChild
  let cycTarget = nodes[rootNode].cycleTarget
  var cycSlope = querySlope
  var cycOffset = queryOffset
  if cycTarget != node:
    accessNode(cycTarget)
    splayNode(cycTarget)
    cycSlope = nodes[cycTarget].pathSlope
    cycOffset = nodes[cycTarget].pathOffset
  if cycSlope == 1:
    if cycOffset == 0:
      return -2
    return -1
  var denom = modulus + 1 - cycSlope
  if denom >= modulus:
    denom -= modulus
  let targetValue = (cycOffset * inverseTable[denom]) mod modulus
  int32((querySlope * targetValue + queryOffset) mod modulus)
```

Checking `cycSlope == 1` before substituting handles inconsistent and underdetermined cycles even when an upstream slope is zero. Amortized cost is $O(\log N)$.

**Edge modification.** Detaches the old outgoing edge, repairs a broken cycle, and links the new edge.

```nim
proc modifyEdge(node: int32, nextSlope: uint32, nextTarget: int32, nextOffset: uint32) =
  if targetNode[node] == nextTarget:
    accessNode(node)
    splayNode(node)
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
    return
  accessNode(node)
  splayNode(node)
  var oldRoot = node
  while nodes[oldRoot].leftChild != 0:
    oldRoot = nodes[oldRoot].leftChild
  if oldRoot == node:
    nodes[node].cycleTarget = 0
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
  else:
    let savedCycleTarget = nodes[oldRoot].cycleTarget
    let cutLeft = nodes[node].leftChild
    nodes[cutLeft].treeParent = 0
    nodes[node].leftChild = 0
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
    if savedCycleTarget != 0 and findTreeRoot(savedCycleTarget) == node:
      splayNode(oldRoot)
      nodes[oldRoot].treeParent = savedCycleTarget
      nodes[oldRoot].cycleTarget = 0
  targetNode[node] = nextTarget
  if findTreeRoot(nextTarget) == node:
    nodes[node].cycleTarget = nextTarget
  else:
    splayNode(node)
    nodes[node].treeParent = nextTarget
```

The fast path updates coefficients in one access when `nextTarget` stays unchanged. Otherwise checking `findTreeRoot(savedCycleTarget) == node` re-links the old cut edge when the cycle breaks.

**Buffered input.** Reads stdin once in $64\text{ KiB}$ blocks and parses integers by index scan.

```nim
proc readAllStdin(): string =
  var buffer = newString(readChunkBytes)
  var content = newStringOfCap(readChunkBytes)
  while true:
    let got = stdin.readBuffer(addr buffer[0], readChunkBytes)
    if got <= 0:
      break
    let prevLen = content.len
    content.setLen(prevLen + got)
    copyMem(addr content[prevLen], addr buffer[0], got)
  content
```

This loop handles arbitrary input sizes, missing trailing newlines, and CRLF line endings without per-line syscalls.

## Complexity

The table breaks down time and space across each phase of the program.

| Phase | Time | Space |
|---|---|---|
| Inverse table | $O(M)$ | $O(M)$ |
| Input read | $O(\text{input bytes})$ | $O(\text{input bytes})$ |
| Initial forest build | $O(N)$ | $O(N)$ |
| Query loop ($Q$ ops) | $O(Q \log N)$ amortized | $O(N)$ |
| Output buffer flush | $O(\text{output bytes})$ | $O(256\text{ KiB})$ |

The inverse table and initial build finish quickly, leaving the dynamic tree to dominate runtime.

The table states the overall asymptotic bounds.

| Measure | Big O |
|---|---|
| Time | $O(M + N + Q \log N)$ |
| Space | $O(M + N + \text{input bytes})$ |

Direct chain traversal takes $O(NQ)$ time in the worst case, while the Link-Cut Tree finishes in $O(Q \log N)$.
