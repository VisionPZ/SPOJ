# VBWORK — Very Boring Homework (SPOJ)

<https://www.spoj.com/problems/VBWORK/>

## Problem

You insert distinct 32-bit signed integers into a binary search tree (BST) in the given order, then render that tree as ASCII art. Instead of printing the whole diagram, you output only requested rectangular slices (fragments) with blank lines omitted.

Each test case gives `N`, then `N` distinct signed 32-bit keys, then `M`, then `M` slice requests. Each slice specifies a 1-based top-left row, top-left column, height `Ri`, and width `Ci`. Print `Case #k:`, then each slice's non-blank rows padded with spaces to exact width `Ci`, followed by a blank line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Keys per case (`N`) | `1 <= N <= 100000` |
| Key range | 32-bit signed integer (`-2147483648` to `2147483647`) |
| Fragments per case (`M`) | `M <= 5` |
| Fragment size (`Ri`, `Ci`) | `1 <= Ri, Ci <= 200` |
| Fragment start coordinates | Positive 32-bit signed integer |
| Judge limit | `2000 ms`, `1536 MB`, `50000 B` source cap |

The `N = 100000` bound with skewed insertion orders drives the design, while each slice stays tiny at most `200` by `200` characters.

The sample case:

```
3
3
3 1 2
2
1 1 5 3
1 2 5 2
6 4 5 6 1 3 2
1
1 1 8 10
10
2 6 7 4 5 3 1 9 10 8
2
1 1 5 5
3 6 5 5
```

```
Case #1:
+-o
|  
o+ 
 | 
 o 

-o
+ 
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
+o---
|    
o  +-
   | 
  +o+

o+   
 |   
 o-+ 
   | 
  +o+

```

## Idea

Sort the keys to find every node's column right away, like placing books in order on a shelf before hanging strings from the ceiling.

Sorting turns the BST into a Cartesian tree (a binary tree ordered by key horizontally and by insertion time vertically). A monotonic stack builds that tree in one linear pass, and an iterative depth-first walk assigns each node's row.

Naive BST insertion takes `O(N^2)` steps on sorted input, and recursive walks overflow the stack on a `100000`-node chain. This program handles every node in linear time after sorting and clips every horizontal dash bar directly into each slice.

## Why It Works

Four facts prove that the Cartesian tree and slice renderer match every drawing rule.

1. Left subtrees sit strictly left of their parent, and right subtrees sit strictly right, so column order matches sorted key order.
2. Each node has a smaller insertion time than every descendant in its subtree, so sorting by key yields a unique min-heap Cartesian tree.
3. A monotonic stack keeping increasing insertion times connects every popped node as a left child and every surviving top as a parent.
4. Every parent-child edge spans disjoint horizontal columns at the parent's row, so clipping each bar to `[colStart, colEnd]` draws each dash once.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `nodeKeys[t]` | Key shifted by `2147483648` so unsigned sorting preserves signed order |
| `insertOrder[r]` | Insertion time of the node at 0-based sorted rank `r` |
| `nodeCol` | 1-based column of rank `r`, equal to `r + 1` |
| `nodeRow` | 1-based row of a node at depth `d`, equal to `2 * d + 1` |
| `pipeRow` | 1-based row holding `|` above a child, equal to `nodeRow + 1` |

Every node's `'o'`, `'+'`, `'|'`, and `'-'` marks follow directly from its sorted rank, child ranks, and depth.

A script-traced worked example for the first sample case (`keys = [3, 1, 2]`):

```
Case #1:
+-o
|  
o+ 
 | 
 o 

-o
+ 
| 
o 
```

Sorting places `1, 2, 3` at ranks `0, 1, 2` with insertion times `1, 2, 0`. Node `3` becomes root at row `1`, column `3`. Its left child `1` sits at row `3`, column `1`, with right child `2` at row `5`, column `2`.

The second slice (`row 1, col 2, 5x2`) skips row `2` because the vertical bar sits at column `1`, leaving four non-blank rows.

## Code

**Fast input and sign-aware scanner.** Reads stdin into one buffer and parses signed 64-bit integers without heap allocations.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] != '-' and data[pos] != '+' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var isNegative = false
  if pos < data.len and data[pos] == '-':
    isNegative = true
    pos += 1
  elif pos < data.len and data[pos] == '+':
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if isNegative:
    return -value
  return value
```

Parsing into `int64` prevents overflow on `-2147483648` and on `rowStart + fragRows - 1` when `rowStart` nears `2147483647`. Skipping whitespace catches extra blank lines, tabs, and CRLF endings in one `O(bytes)` scan.

**Three-pass LSD radix sort.** Orders `nodeCount` indices by unsigned key value in linear time with fixed cache-friendly buckets.

```nim
proc radixPass(nodeCount: int, shiftBits: int, bucketMask: uint32, bucketLimit: int, src: var array[maxNodeCount, int32], dst: var array[maxNodeCount, int32]) =
  for bucketIdx in 0..<bucketLimit:
    radixCounts[bucketIdx] = 0
  for idx in 0..<nodeCount:
    let digitVal = int((nodeKeys[int(src[idx])] shr shiftBits) and bucketMask)
    radixCounts[digitVal] += 1
  var runningPos = 0'i32
  for bucketIdx in 0..<bucketLimit:
    let freq = radixCounts[bucketIdx]
    radixCounts[bucketIdx] = runningPos
    runningPos += freq
  for idx in 0..<nodeCount:
    let nodeIdx = src[idx]
    let digitVal = int((nodeKeys[int(nodeIdx)] shr shiftBits) and bucketMask)
    let writePos = int(radixCounts[digitVal])
    radixCounts[digitVal] += 1
    dst[writePos] = nodeIdx
```

Three passes of `11`, `11`, and `10` bits cover all 32 key bits without recursion or comparison-sort worst cases. Shifting signed keys by `signOffset` avoids negative bucket indices. Total cost is `O(N + B)` with `B = 2048`.

**Cartesian tree construction.** Builds `leftChild` and `rightChild` in one pass with a monotonic stack ordered by insertion time.

```nim
  var stackTop = -1
  for rankIdx in 0..<nodeCount:
    leftChild[rankIdx] = -1
    rightChild[rankIdx] = -1
    var lastPopped = -1'i32
    let curTime = insertOrder[rankIdx]
    while stackTop >= 0 and insertOrder[int(workStack[stackTop])] > curTime:
      lastPopped = workStack[stackTop]
      stackTop -= 1
    if stackTop >= 0:
      rightChild[int(workStack[stackTop])] = int32(rankIdx)
    if lastPopped >= 0:
      leftChild[rankIdx] = lastPopped
    stackTop += 1
    workStack[stackTop] = int32(rankIdx)
```

Each rank is pushed once and popped at most once, keeping the loop strictly `O(N)`. Because insertion time `0` is the global minimum, `workStack[0]` always holds the root rank when the loop ends.

**Iterative depth assignment.** Walks the tree using the same array stack to record each node's depth without recursion.

```nim
  let rootRank = int(workStack[0])
  nodeDepth[rootRank] = 0
  workStack[0] = int32(rootRank)
  var dfsTop = 0
  while dfsTop >= 0:
    let curRank = int(workStack[dfsTop])
    dfsTop -= 1
    let nextDepth = nodeDepth[curRank] + 1
    let leftIdx = int(leftChild[curRank])
    if leftIdx >= 0:
      nodeDepth[leftIdx] = nextDepth
      dfsTop += 1
      workStack[dfsTop] = int32(leftIdx)
    let rightIdx = int(rightChild[curRank])
    if rightIdx >= 0:
      nodeDepth[rightIdx] = nextDepth
      dfsTop += 1
      workStack[dfsTop] = int32(rightIdx)
```

An explicit stack eliminates call-stack overflow on a `100000`-node chain. Every node is visited once in `O(N)` time.

**Clipped fragment rendering and buffered output.** Scans nodes whose row or pipe row overlaps the slice, clips dash spans, and skips blank lines.

```nim
      if nodeRow >= rowStart and nodeRow <= rowEnd:
        let gridRowOffset = int(nodeRow - rowStart) * fragCols
        if nodeCol >= colStart and nodeCol <= colEnd:
          fragGrid[gridRowOffset + int(nodeCol - colStart)] = 'o'
        if leftIdx >= 0:
          let childCol = int64(leftIdx) + 1
          if childCol >= colStart and childCol <= colEnd:
            fragGrid[gridRowOffset + int(childCol - colStart)] = '+'
          let dashLeft = if childCol + 1 > colStart: childCol + 1 else: colStart
          let dashRight = if nodeCol - 1 < colEnd: nodeCol - 1 else: colEnd
          if dashLeft <= dashRight:
            for colPos in int(dashLeft - colStart)..int(dashRight - colStart):
              fragGrid[gridRowOffset + colPos] = '-'
```

Checking row overlap without skipping columns outside `[colStart, colEnd]` catches long dash bars crossing straight across a slice. Buffered writes flush every `262144` bytes to avoid per-line stream overhead.

## Complexity

The phase-by-phase time and space cost per test case:

| Phase | Time | Space |
|---|---|---|
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Three-pass radix sort | `O(N + B)` (`B = 2048`) | `O(N + B)` |
| Cartesian tree and depth walk | `O(N)` | `O(N)` |
| Render `M` fragments | `O(M * (N + Ri * Ci))` | `O(Ri * Ci)` |
| Buffered output | `O(output bytes)` | `O(2^18)` |

Fixed global arrays hold all working buffers so repeated cases perform zero extra allocations.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(M * N + M * Ri * Ci)` |
| Space | `O(N + Ri * Ci)` |

Naive pointer insertion degrades to `O(N^2)` on sorted keys, whereas this approach stays linear in `N` for every tree shape.
