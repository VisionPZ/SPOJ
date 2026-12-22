# MAIN75 — BST again (SPOJ)

https://www.spoj.com/problems/MAIN75/

## Problem

You have `N` nodes labeled `1` through `N`. Count how many distinct binary search trees (BSTs) hold these nodes with exact height `H`.

Two BSTs differ when at least one node has a different parent in the two trees. Height equals the edge count on the longest path from the root to a leaf, so one node has height `0`.

Input starts with `T`, the number of queries. Each of the next `T` lines gives two integers `N` and `H`. Print one answer per query modulo `1000000007`.

The table summarizes the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10` |
| Node count `N` | `1 <= N <= 500` |
| Target height `H` | `0 <= H <= 500` |
| Output modulus | `1000000007` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every query fits inside a `500 x 500` table.

Sample input:

```text
1
2 1
```

Sample output:

```text
2
```

## Idea

Think of measuring how many boxes fit under a shelf of height `H`, then removing those that fit under `H - 1`. Counting trees with height **at most** `H` splits cleanly at the root, and subtracting the `H - 1` count isolates exact height `H`.

This program uses bottom-up dynamic programming (DP) with two rolling rows of length `maxNodes + 1`. Each state `(nodeCount, height)` pairs symmetric left and right subtrees in `O(nodeCount / 2)` steps per height. Generating every permutation of `1..N` takes `O(N!)` time, which explodes far beyond the limit even for `N = 15`.

One difference between two cumulative counts turns a coupled height constraint into one small table sweep.

## Why It Works

1. Any unlabeled rooted binary tree shape on `N` nodes maps to exactly one BST on labels `1..N`. Inorder traversal fixes the unique label at every node.
2. Picking root `k + 1` leaves `k` smaller nodes on the left and `N - 1 - k` larger nodes on the right. The two subtrees are independent.
3. A tree has height at most `H` if and only if both subtrees have height at most `H - 1`. Empty subtrees count as `1` way for every `H >= 0`.
4. Exact height `H` equals `le[N][H] - le[N][H - 1]` modulo `1000000007` for `H >= 1`. When `H = 0`, only `N = 1` gives `1`.
5. No `N`-node tree reaches height `H >= N`. No tree of height at most `H` holds more than `2^(H + 1) - 1` nodes.
6. Left-right symmetry pairs index `leftSize` with `nodeCount - 1 - leftSize`, cutting inner-loop work in half.
7. Because `16 * 1000000006^2 < 2^64`, the inner loop accumulates up to `16` products in `uint64` before reducing modulo `1000000007`.

The table defines every term used by the recurrence.

| Term | Meaning |
| :--- | :--- |
| `le[n][h]` | BST count on `n` nodes with height at most `h` |
| `eq[n][h]` | BST count on `n` nodes with exact height `h` |
| `k` | Left subtree node count (`0 <= k <= n - 1`) |
| `maxChildNodes` | Maximum nodes in a subtree of height `h - 1`, capped by `2^h - 1` |
| `chunkLimit` | Number of products (`16`) summed before one modulo reduction |

Every recurrence step relies only on the previous height row.

The table lists `le[n][h]` for small sizes generated from the recurrence.

| `n` | `h = 0` | `h = 1` | `h = 2` | `h = 3` |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | `1` | `1` | `1` |
| `1` | `1` | `1` | `1` | `1` |
| `2` | `0` | `2` | `2` | `2` |
| `3` | `0` | `1` | `5` | `5` |
| `4` | `0` | `0` | `6` | `14` |

Each cell sums `le[k][h - 1] * le[n - 1 - k][h - 1]` across all root choices `k`.

For `n = 4` and `h = 2`, the four roots contribute `1*1 + 1*2 + 2*1 + 1*1 = 6`. Subtracting `le[4][1] = 0` leaves `eq[4][2] = 6`.

The table shows the resulting exact counts `eq[n][h]`.

| `n` | `h = 0` | `h = 1` | `h = 2` | `h = 3` |
| :--- | :--- | :--- | :--- | :--- |
| `1` | `1` | `0` | `0` | `0` |
| `2` | `0` | `2` | `0` | `0` |
| `3` | `0` | `1` | `4` | `0` |
| `4` | `0` | `0` | `6` | `8` |

Every row sums to the `n`-th Catalan number (`1, 2, 5, 14`).

## Code

These constants fix the modulus, ASCII digit base, flush size, and reduction chunk size.

```nim
const
  moduloValue: uint64 = 1000000007'u64
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  chunkLimit = 16
  maxFullHeight = 8
```

`chunkLimit = 16` prevents `uint64` overflow while avoiding a division on every iteration. `maxFullHeight = 8` marks the last height where `2^(h + 1) - 1` stays below `500`.

The input scanner reads non-negative integers straight from the buffered stdin string.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (int(inputData[scanPos]) < firstDigitValue or int(inputData[scanPos]) > firstDigitValue + 9):
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = value
```

Skipping non-digits handles blank lines, tabs, extra spaces, and leading zeros without extra allocations. The cost is linear in the input byte count.

The query reader records bounds and answers `H = 0` and impossible `H >= N` queries immediately.

```nim
for queryIndex in 0 ..< caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  let targetHeight = nextInt(inputData, scanPos)
  queryNodes[queryIndex] = nodeCount
  queryHeights[queryIndex] = targetHeight
  if targetHeight == 0:
    if nodeCount == 1:
      atMostCurrent[queryIndex] = 1'u64
  elif targetHeight < nodeCount:
    if nodeCount > maxNodes:
      maxNodes = nodeCount
    if targetHeight > maxHeight:
      maxHeight = targetHeight
```

Queries with `targetHeight >= nodeCount` keep both accumulators at `0`, so the sweep skips them. The loop runs `caseCount` times.

The rolling DP sweep computes row `height` from row `height - 1` and captures matching query checkpoints.

```nim
  for height in 1 .. maxHeight:
    let maxChildNodes = if height <= maxFullHeight + 1: (1 shl height) - 1 else: maxNodes
    let maxCurrentNodes = if height <= maxFullHeight: (1 shl (height + 1)) - 1 else: maxNodes
    let upperNodes = if maxCurrentNodes < maxNodes: maxCurrentNodes else: maxNodes
    for nodeCount in 2 .. upperNodes:
      if nodeCount <= height:
        currRow[nodeCount] = prevRow[nodeCount]
      else:
        let halfCount = nodeCount div 2
        var lowLeft = nodeCount - 1 - maxChildNodes
        if lowLeft < 0:
          lowLeft = 0
        var sumPairs: uint64 = 0'u64
        var chunkCount = 0
        for leftSize in lowLeft ..< halfCount:
          sumPairs = sumPairs + prevRow[leftSize] * prevRow[nodeCount - 1 - leftSize]
          inc chunkCount
          if chunkCount == chunkLimit:
            sumPairs = sumPairs mod moduloValue
            chunkCount = 0
        sumPairs = (sumPairs mod moduloValue) * 2'u64
        if (nodeCount and 1) == 1:
          let midValue = prevRow[halfCount]
          sumPairs = sumPairs + midValue * midValue
        currRow[nodeCount] = sumPairs mod moduloValue
    swap(prevRow, currRow)
    for queryIndex in 0 ..< caseCount:
      let targetHeight = queryHeights[queryIndex]
      let nodeCount = queryNodes[queryIndex]
      if targetHeight < nodeCount:
        if targetHeight == height:
          atMostCurrent[queryIndex] = prevRow[nodeCount]
        elif targetHeight == height + 1:
          atMostPrevious[queryIndex] = prevRow[nodeCount]
```

Copying `prevRow[nodeCount]` when `nodeCount <= height` reuses the saturated Catalan value in `O(1)` time. `lowLeft` skips child sizes above `2^height - 1`, and `swap` keeps memory at two rows.

The output loop computes each modular difference into one buffered string and flushes at the end.

```nim
var outputBuffer = ""
for queryIndex in 0 ..< caseCount:
  let answer = (atMostCurrent[queryIndex] + moduloValue - atMostPrevious[queryIndex]) mod moduloValue
  appendFlush(outputBuffer, answer)

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

Adding `moduloValue` before subtracting guarantees a non-negative `uint64` result when `atMostCurrent < atMostPrevious`.

## Complexity

The table reports time and space for each phase and the full program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and query setup | `O(bytes + T)` | `O(bytes + T)` |
| Rolling DP sweep | `O(maxHeight * maxNodes^2)` | `O(maxNodes)` |
| Query checkpoint scan | `O(maxHeight * T)` | `O(T)` |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| Total | `O(maxHeight * maxNodes^2 + maxHeight * T)` | `O(bytes + maxNodes + T)` |

Even at the worst limit (`maxNodes = 500`, `maxHeight = 499`), symmetry performs about `21` million multiply-add steps with `1.3` million modulo reductions. In contrast, enumerating all `N!` insertion orders grows super-exponentially and exceeds every feasible budget past `N = 14`.

Two rolling rows keep DP memory under `10 KB` while finishing well inside the one-second bound.
