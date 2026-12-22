# OHANIBTR — Ohani And Binary Search Tree (SPOJ)

Problem URL: https://www.spoj.com/problems/OHANIBTR/

## Problem

Given a permutation of integers `1` through `N`, sort it by moving any single element to any position per step.
Report the minimum step count and the parent of every value `1` through `N` in the unique Complete Binary Search Tree (CBST) built from `1..N`.

A binary tree is complete when every level except possibly the last is full and the last level packs left.
A binary tree is a binary search tree when every left-subtree value is smaller than its root and every right-subtree value is larger.

Input starts with `T`, followed by `T` pairs of lines: `N` and `N` distinct integers from `1` to `N`.
Output prints three lines per case: `Case X:`, `Minimum Move: M`, and the space-separated parent of each value `1..N` (`-1` for the root).

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 5` |
| Array length `N` | `1 <= N <= 100000` |
| Element values | Permutation of `1..N` |
| Time limit | `0.5s` (`500 ms`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives one permutation of length `4`.

```text
1
4
1 4 2 3
```

The sample output prints the minimum moves and CBST parents.

```text
Case 1:
Minimum Move: 1
2 3 -1 3
```

## Idea

Sorting by relocating any card in a deck leaves one increasing chain untouched and moves every other card once.
The minimum moves equal `N - LIS`.
Here `LIS` is the longest increasing subsequence (values in increasing order, not always adjacent).

The CBST shape depends only on `N`, because a complete binary tree has a fixed heap-indexed layout (`2*u` left, `2*u+1` right).
Walking that layout in-order assigns `1..N` in strictly increasing order, so each node's parent is read directly from `u shr 1`.

Trying all move sequences or rebuilding balanced trees from scratch wastes exponential or quadratic time.
Patience-sorting binary search finds `LIS` in `O(N log N)` time, and iterative in-order traversal fills all parents in `O(N)` time.

The whole problem splits into one streaming `LIS` pass and one linear tree walk.

## Why It Works

1. Any subset of elements kept unmoved must already appear in increasing order in the input.
   Every other element can be moved once directly into its final sorted slot, so the minimum move count is `N - LIS`.
2. In patience sorting, `lisTails[k]` stores the smallest ending value of any increasing subsequence of length `k + 1` seen so far.
   Replacing the first entry `>= currentValue` keeps `lisTails` strictly sorted and maximizes future extension chances.
3. Because values are distinct, `currentValue` strictly extends `lisTails` whenever it exceeds the last active tail.
   Otherwise binary search finds the unique replacement index in `O(log N)` comparisons.
4. In a complete binary tree of `N` nodes, node `1` is the root.
   Node `u` has left child `2*u`, right child `2*u + 1`, and parent `u shr 1`.
   In-order traversal visits left subtree, node, then right subtree, which matches the binary search tree ordering property uniquely.
5. Since `N <= 100000`, the tree height is at most `16`, so an explicit stack of size `32` handles every traversal without recursion.
   Reading `nodeValue[nodeIdx shr 1]` yields each value's parent directly in one pass.

This table maps each formula term to its meaning.

| Term | Meaning |
| --- | --- |
| `lisTails[k]` | Smallest ending value of an increasing subsequence of length `k + 1` |
| `N - lisLength` | Minimum element relocations needed to sort the permutation |
| `visitedNode shl 1` | Left child index in the 1-based complete binary tree |
| `(visitedNode shl 1) + 1` | Right child index in the 1-based complete binary tree |
| `nodeIdx shr 1` | Parent index of node `nodeIdx` for `nodeIdx >= 2` |

This worked example traces the sample permutation `1 4 2 3` and the 4-node complete tree.

| Step / Node | State or Assignment | Result |
| --- | --- | --- |
| Read `1, 4, 2, 3` | `lisTails`: `[1]` -> `[1, 4]` -> `[1, 2]` -> `[1, 2, 3]` | `lisLength = 3`, moves `4 - 3 = 1` |
| In-order `4, 2, 1, 3` | `nodeValue`: `[4]=1`, `[2]=2`, `[1]=3`, `[3]=4` | Sorted values match in-order positions |
| Root `1` | `parentValue[nodeValue[1]] = -1` | `parentValue[3] = -1` |
| Nodes `2, 3, 4` | `parentValue[2]=3`, `parentValue[4]=3`, `parentValue[1]=2` | Output `2 3 -1 3` |

Every move count and parent pointer matches the sample output byte for byte.
All arrays use `int32` and grow only when a larger `N` arrives, keeping memory minimal and reusable across test cases.

## Code

Bulk input reads stdin in 64 KiB chunks into one buffer to avoid per-line syscall overhead.

```nim
proc readAllInput(): string =
  result = newStringOfCap(inputChunkBytes)
  var chunk = newString(inputChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], inputChunkBytes)
    if bytesRead == 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

The loop exits when `readBuffer` returns `0` at end of file.
Appending chunks with `copyMem` handles short reads, blank lines, tabs, and CRLF line endings cleanly.
Total cost is `O(input bytes)`.

The hand scanner parses non-negative integers directly from the input buffer with zero token allocations.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(inputData[scanPos]) - firstDigitValue
    inc(scanPos)
  return parsedValue
```

Skipping non-digit bytes handles arbitrary whitespace and leading zeros safely because all inputs are positive.
Subtracting `firstDigitValue` (`48`) converts ASCII digits directly to integers.
Total cost across the whole file is `O(input bytes)`.

Patience-sorting binary search computes `LIS` while streaming values directly from the scanner.

```nim
proc findLongestIncreasing(inputData: string, scanPos: var int, nodeCount: int,
                           lisTails: var seq[int32]): int =
  var lisLength = 0
  for itemIdx in 0 ..< nodeCount:
    let currentValue = int32(nextInt(inputData, scanPos))
    if lisLength == 0 or currentValue > lisTails[lisLength - 1]:
      lisTails[lisLength] = currentValue
      inc(lisLength)
    else:
      var leftIndex = 0
      var rightIndex = lisLength - 1
      while leftIndex < rightIndex:
        let midIndex = (leftIndex + rightIndex) shr 1
        if lisTails[midIndex] < currentValue:
          leftIndex = midIndex + 1
        else:
          rightIndex = midIndex
      lisTails[leftIndex] = currentValue
  return lisLength
```

The loop runs `nodeCount` times without storing the raw permutation array.
The fast branch appends strictly increasing values in `O(1)` time without entering binary search.
The `else` branch keeps `leftIndex < rightIndex` so every iteration shrinks the interval strictly and stops at the first tail `>= currentValue`.

Iterative in-order traversal labels the complete binary tree and records parent values by bit shift.

```nim
proc buildCompleteBstParents(nodeCount: int, nodeValue: var seq[int32],
                             parentValue: var seq[int32]) =
  var visitStack: array[stackCapacity, int]
  var stackTop = 0
  var currentNode = 1
  var nextValue = 1
  while currentNode <= nodeCount or stackTop > 0:
    while currentNode <= nodeCount:
      visitStack[stackTop] = currentNode
      inc(stackTop)
      currentNode = currentNode shl 1
    dec(stackTop)
    let visitedNode = visitStack[stackTop]
    nodeValue[visitedNode] = int32(nextValue)
    inc(nextValue)
    currentNode = (visitedNode shl 1) + 1
  parentValue[int(nodeValue[1])] = -1'i32
  for nodeIdx in 2 .. nodeCount:
    parentValue[int(nodeValue[nodeIdx])] = nodeValue[nodeIdx shr 1]
```

Each node `1..nodeCount` is pushed and popped once, bounding total stack work at `2 * nodeCount`.
`stackCapacity = 32` covers trees up to billions of nodes, avoiding call-stack overflow.
Setting `parentValue[int(nodeValue[nodeIdx])] = nodeValue[nodeIdx shr 1]` maps every non-root value to its parent in one linear pass.

Buffered output flushes every `256 KiB` (`1 shl 18`) and writes any remaining bytes once at the end.

```nim
    for value in 1 .. nodeCount:
      if value > 1:
        outputBuffer.add(' ')
      outputBuffer.add($parentValue[value])
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` avoids per-number syscalls and caps memory at the block size.
The final check guarantees no trailing output bytes remain unwritten.
Total write cost is `O(output bytes)`.

## Complexity

These bounds cover every phase per test case and across the full run.

| Phase | Time | Space |
| --- | --- | --- |
| Input read and scan | `O(N)` | `O(input bytes)` |
| `LIS` via patience sorting | `O(N log N)` | `O(N)` (`lisTails`) |
| CBST in-order and parent fill | `O(N)` | `O(N)` (`nodeValue`, `parentValue`) |
| Buffered output | `O(N)` | `O(1)` (`256 KiB` buffer) |
| Total per run (`T` cases) | `O(sum(N log N))` | `O(input bytes + max N)` |

Dynamic-programming `LIS` would take `O(N^2)` time, reaching `10^10` steps at `N = 100000`.
Patience sorting plus iterative heap-indexed traversal solves the full `T = 5, N = 100000` bound comfortably inside `500 ms`.
