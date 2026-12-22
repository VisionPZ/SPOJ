# CODESPTE — Bytelandian Tours (SPOJ)

https://www.spoj.com/problems/CODESPTE/

## Problem

You get a tree (connected graph without cycles) of `N` cities and `N - 1` two-way roads.
New two-way roads link every pair of cities at exact distance 2 on the old roads.
Count how many tours start at city `0`, visit every city once, and return to city `0`, modulo `1000000007`.

Input starts with test count `T`.
Each test case gives `N`, then `N - 1` lines with endpoints `ai` and `bi`.
Output prints `T` lines with one answer per test case.

This table lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 20` |
| Cities `N` | `1 <= N <= 10000` |
| City labels `ai, bi` | `0 <= ai, bi < N` |
| Modulus | `1000000007` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All city IDs are non-negative integers fitting in 32 bits, while answers fit in 64 bits modulo `1000000007`.

Sample input and output:

```text
Input:
2
3
0 1
1 2
5
0 1
1 2
2 3
2 4

Output:
2
4
```

## Idea

Think of a valid tour as a two-lane highway down one central spine of the tree.
A city is internal when its original degree is at least 2, and a leaf otherwise.
The squared graph has a tour if and only if the internal cities form a single path, which makes the tree a caterpillar.

Every leaf group attached to an internal city can be visited in any permutation inside its lane.
The algorithm counts degrees, classifies each edge's endpoints in one linear pass, and multiplies leaf factorials in `O(N)` time per case.
Checking every permutation or running bitmask DP takes exponential time and fails for `N = 10000`.

One star check and one degree pass solve the entire problem without building adjacency lists.

## Why It Works

1. A leaf (degree 1) connects only to its parent and vertices at distance 2 from itself (the parent's other neighbors).
2. Suppose an internal city `c` has 3 or more internal neighbors `u1, u2, u3`.
   Each branch beyond `ui` holds a nonempty vertex set outside `{c, ui}` that meets the rest of the tree only at `c` and `ui`.
   Every tour needs at least one edge from `c` into each of the 3 branches, forcing degree 3 at `c`.
3. When every internal city has at most 2 internal neighbors, the internal subgraph (connected because the input is a tree) forms one path `v1 - v2 - ... - vk`.
4. If `k <= 1`, every pair of cities has distance at most 2, so the squared graph is a complete graph (all pairs connected).
   Starting at city `0`, the remaining `N - 1` cities appear in any order, giving `(N - 1)!` tours.
5. If `k >= 2`, end leaf groups `L1` and `Lk` have no edges to each other, so the tour weaves two strands along the spine.
   Each leaf group `Li` of size `li` stays consecutive inside its strand (empty groups jump directly across distance 2), giving `li!` orders.
   Choosing the traversal direction from city `0` doubles the total count.

This table summarizes each term in the counting formula.

| Case | Condition | Answer (mod `1000000007`) |
| :--- | :--- | :--- |
| Small or star tree | `internalCount <= 1` | `(N - 1)!` |
| Non-caterpillar | some internal city has `internalDegrees[v] > 2` | `0` |
| Caterpillar spine | `internalCount >= 2` and all `internalDegrees[v] <= 2` | `2 * prod(leafCounts[v]!)` over internal `v` |

The product multiplies factorials over internal cities only, with `0! = 1` for spine cities without leaves.

Worked example on sample case 2 (`N = 5`, edges `(0,1), (1,2), (2,3), (2,4)`):

This table records the vertex counts after scanning all 4 edges.

| City | Degree | Role | Internal neighbors | Leaf neighbors |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | leaf | `1` | `0` |
| `1` | `2` | internal | `1` | `1` |
| `2` | `3` | internal | `1` | `2` |
| `3` | `1` | leaf | `1` | `0` |
| `4` | `1` | leaf | `1` | `0` |

There are 2 internal cities (`1` and `2`), both with at most 2 internal neighbors, so the answer is `2 * 1! * 2! = 4`.

By contrast, on the 7-city subdivided claw `(0,1), (1,2), (0,3), (3,4), (0,5), (5,6)`, city `0` has degree `3` and `3` internal neighbors (`1, 3, 5`).
Because `3 > 2`, no tour exists and the answer is `0`.

Numeric guard notes:
All products take modulo `1000000007` in 64-bit signed integers.
Because `1000000006 * 1000000006` is about `1.0e18`, well below `9.22e18`, multiplication never overflows `int64`.
For `N = 1` and `N = 2`, `internalCount` is `0`, so `(N - 1)!` returns `1`.

## Code

Compiler pragmas and constants:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  modValue: int64 = 1000000007'i64
  maxNodes = 10000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
```

These lines disable runtime checks and define fixed limits once.
`flushBlockBytes` keeps output flushes batched at 256 KiB instead of writing per line.
Cost is `O(1)`.

Hand integer scanner over the buffered input:

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let digitCode = int(inputData[scanPos])
    if digitCode >= firstDigitValue and digitCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digitCode = int(inputData[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  result = value
```

`scanPos` advances monotonically through `inputData` and skips whitespace, blank lines, and carriage returns.
Because all inputs are non-negative, skipping non-digits avoids sign handling and allocates zero token strings.
Total cost across the whole run is `O(input bytes)`.

Factorial table and bulk input read:

```nim
  var factorials = newSeq[int64](maxNodes + 1)
  factorials[0] = 1'i64
  for nodeIdx in 1..maxNodes:
    factorials[nodeIdx] = (factorials[nodeIdx - 1] * int64(nodeIdx)) mod modValue

  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add(' ')
```

Factorials up to `10000` are computed once before the test-case loop.
Adding `' '` after each line stops tokens on adjacent lines from merging after newlines are stripped.
Cost is `O(maxNodes + input bytes)`.

Per-case reset, edge read, and degree pass:

```nim
    let cityCount = nextInt(inputData, scanPos)
    let edgeCount = cityCount - 1
    for nodeIdx in 0..<cityCount:
      degrees[nodeIdx] = 0
      leafCounts[nodeIdx] = 0
      internalDegrees[nodeIdx] = 0

    for edgeIdx in 0..<edgeCount:
      let firstCity = nextInt(inputData, scanPos)
      let secondCity = nextInt(inputData, scanPos)
      edgeStart[edgeIdx] = int32(firstCity)
      edgeEnd[edgeIdx] = int32(secondCity)
      inc degrees[firstCity]
      inc degrees[secondCity]
```

Resetting only `0..<cityCount` prevents stale counts from leaking between cases while keeping tiny cases fast.
Flat `edgeStart` and `edgeEnd` arrays avoid adjacency-list allocations and recursion.
Cost is `O(N)` per test case.

Edge classification into internal and leaf neighbors:

```nim
    for edgeIdx in 0..<edgeCount:
      let firstCity = int(edgeStart[edgeIdx])
      let secondCity = int(edgeEnd[edgeIdx])
      if degrees[firstCity] >= 2:
        if degrees[secondCity] >= 2:
          inc internalDegrees[firstCity]
        else:
          inc leafCounts[firstCity]
      if degrees[secondCity] >= 2:
        if degrees[firstCity] >= 2:
          inc internalDegrees[secondCity]
        else:
          inc leafCounts[secondCity]
```

Each edge runs from `0` to `cityCount - 2` and updates both endpoints when they are internal.
Checking `degrees[...] >= 2` separates spine neighbors from leaves without storing a neighbor list.
Cost is `O(N)` per test case.

Answer calculation and buffered output:

```nim
    var internalCount = 0
    for nodeIdx in 0..<cityCount:
      if degrees[nodeIdx] >= 2:
        inc internalCount

    var answer: int64 = 0
    if internalCount <= 1:
      answer = factorials[cityCount - 1]
    else:
      var ways: int64 = 2
      for nodeIdx in 0..<cityCount:
        if degrees[nodeIdx] >= 2:
          if internalDegrees[nodeIdx] > 2:
            ways = 0
            break
          ways = (ways * factorials[int(leafCounts[nodeIdx])]) mod modValue
      answer = ways

    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Handling `internalCount <= 1` separately avoids doubling the star and tiny-tree counts `(N - 1)!`.
Any internal node with `internalDegrees[nodeIdx] > 2` stops early with `ways = 0`, and remaining output flushes once at the end.
Cost is `O(N)` per test case.

## Complexity

This table breaks down time and space costs across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Factorial precomputation | `O(maxNodes)` | `O(maxNodes)` |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Degree and edge passes | `O(sum N)` | `O(maxNodes)` |
| Product and output | `O(sum N + T)` | `O(flushBlockBytes)` |
| **Total** | **`O(maxNodes + input bytes + sum N)`** | **`O(maxNodes + input bytes)`** |

Naive bitmask DP over the squared graph takes `O(2^N * N^2)` time and `O(2^N * N)` memory, which blows up past `N = 20`.
Flat edge passes with precomputed factorials keep both time and memory linear in the input size.
