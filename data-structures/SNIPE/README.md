# SNIPE — Run, Snipe, Run (SPOJ)

Problem URL: https://www.spoj.com/problems/SNIPE/

## Problem

Each test case gives a list of 2D locations relative to the origin.
A snipe starts at the origin and visits locations moving north, east, or both.
Find the minimum number of snipes needed to visit every location in the list.

Input holds several test cases terminated by a line containing `0`.
Each case starts with an integer `N`, followed by `N` lines of east and north coordinates `ei` and `ni`.
Output prints one integer per line: the minimum number of snipes for that case.

The table lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Locations per case (`N`) | `1 <= N <= 1000` |
| Coordinates (`ei`, `ni`) | `0 <= ei, ni <= 10000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every coordinate stays non-negative and fits inside 14 bits.

Sample input:

```
5
1 1
2 2
3 3
4 4
5 5
5
1 5
2 4
3 3
4 2
5 1
5
0 1
1 1
1 2
2 2
2 3
0
```

Sample output:

```
1
5
1
```

## Idea

Think of sorting cards by east position and tracking the largest conflict row you can still keep.
By Dilworth's theorem (minimum chain cover equals maximum antichain size), the answer equals the longest strictly decreasing north sequence.
Sorting packed `(east, north)` keys ascending followed by binary-search patience sorting computes this in `O(N log N)` time per case.

Checking every subset or running graph matching takes quadratic or cubic work on `N = 1000`.
Takeaway: pack coordinates, sort ascending, and compute the longest strictly decreasing north subsequence.

## Why It Works

1. One snipe visits location `u` before location `v` exactly when `u.east <= v.east` and `u.north <= v.north`.
2. This rule defines a partial order (a relation with no cycles and clear direction).
3. Two locations cannot share one snipe when one lies strictly east and strictly south of the other.
4. A set of pairwise conflicting locations forms an antichain (no two members can share a snipe).
5. Sorting by `(east ascending, north ascending)` places ties on the same east value in non-decreasing north order.
6. Any strictly decreasing subsequence of `north` values selects strictly increasing `east` values and strictly decreasing `north` values.
7. Equal `east` pairs and duplicate locations cannot both appear because `north` must strictly decrease.
8. Inverting `north` to `maxCoordValue - north` turns a strictly decreasing search into a standard strictly increasing search.

The table explains each term used by the algorithm.

| Term | Meaning |
| :--- | :--- |
| `packed key` | `(eastCoord shl 16) or northCoord`, sorting east first and north second |
| `invertedNorth` | `10000 - northCoord`, turning decreasing north values into increasing values |
| `tails[len]` | smallest `invertedNorth` ending an increasing sequence of length `len + 1` |
| `tailsLen` | length of the longest sequence found so far |

Every coordinate fits below `65536`, so the 16-bit shift keeps the east and north parts separate.

Walk through the input `(1, 2), (1, 5), (2, 4), (3, 1), (3, 3)` after sorting ascending.

| Point `(east, north)` | `invertedNorth` | Replace index | `tails` | Active `north` values |
| :--- | :--- | :--- | :--- | :--- |
| `(1, 2)` | `9998` | `0` | `[9998]` | `[2]` |
| `(1, 5)` | `9995` | `0` | `[9995]` | `[5]` |
| `(2, 4)` | `9996` | `1` | `[9995, 9996]` | `[5, 4]` |
| `(3, 1)` | `9999` | `2` | `[9995, 9996, 9999]` | `[5, 4, 1]` |
| `(3, 3)` | `9997` | `2` | `[9995, 9996, 9997]` | `[5, 4, 3]` |

The final `tailsLen` equals `3`, matching the antichain `(1, 5), (2, 4), (3, 3)` and three snipe routes.

Guard note: binary search uses `<` (`tails[midIndex] < invertedNorth`) so equal `north` values overwrite instead of extending the count.
All input values are non-negative integers, so no floating-point rounding or negative sign branch applies.

## Code

Read all standard input into one growing buffer in `1 shl 18`-byte chunks.

```nim
proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], readChunkBytes)
    if gotBytes == 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)
```

Loop bound: stops when `readBuffer` returns zero bytes at end of file.
Trap avoided: line-by-line reads break formatting assumptions and pay extra calls per line.
Cost: `O(B)` time and `O(B)` memory for `B` input bytes.

Scan one non-negative integer by index without allocating tokens.

```nim
proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= zeroDigit and byteVal <= nineDigit:
      break
    inc scanPos
  if scanPos >= inputLen:
    return -1
  var parsedVal = 0
  while scanPos < inputLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < zeroDigit or byteVal > nineDigit:
      break
    parsedVal = parsedVal * 10 + (byteVal - zeroDigit)
    inc scanPos
  return parsedVal
```

Loop bound: advances `scanPos` monotonically across `0 ..< inputLen`.
Trap avoided: returning `-1` at end of file stops cleanly even without a trailing newline.
Cost: `O(D)` per integer of `D` digits and zero heap allocations.

Sort packed coordinates and compute the longest strictly decreasing north subsequence.

```nim
proc minSnipeCount(
  points: var seq[int],
  tails: var array[maxPlaces, int],
  placeCount: int
): int =
  points.setLen(placeCount)
  sort(points, system.cmp[int])
  var tailsLen = 0
  for i in 0 ..< placeCount:
    let northCoord = points[i] and 65535
    let invertedNorth = maxCoordValue - northCoord
    var leftIndex = 0
    var rightIndex = tailsLen
    while leftIndex < rightIndex:
      let midIndex = (leftIndex + rightIndex) shr 1
      if tails[midIndex] < invertedNorth:
        leftIndex = midIndex + 1
      else:
        rightIndex = midIndex
    tails[leftIndex] = invertedNorth
    if leftIndex == tailsLen:
      inc tailsLen
  return tailsLen
```

Loop bound: runs `placeCount` outer steps and at most `ceil(log2(placeCount))` binary-search steps per item.
Trap avoided: `tails[midIndex] < invertedNorth` enforces strict increase so equal `north` values do not inflate the answer.
Cost: `O(N log N)` time and `O(1)` extra work memory.

Driver loop: reuse `points`, `tails`, and `outputBuffer` across all cases and flush in blocks.

```nim
proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var points = newSeq[int](maxPlaces)
  var tails: array[maxPlaces, int]
  while true:
    let placeCount = nextInt(inputData, scanPos, inputLen)
    if placeCount <= 0:
      break
    points.setLen(placeCount)
    for i in 0 ..< placeCount:
      let eastCoord = nextInt(inputData, scanPos, inputLen)
      let northCoord = nextInt(inputData, scanPos, inputLen)
      points[i] = (eastCoord shl eastShift) or northCoord
    let snipeCount = minSnipeCount(points, tails, placeCount)
    outputBuffer.add $snipeCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Loop bound: executes once per test case until `0` or end of file.
Trap avoided: reusing buffers avoids repeated allocations and flushes output only in `flushBlockBytes` chunks.
Cost: `O(sum(N log N) + B)` total time.

## Complexity

The table summarizes time and space across every phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and scan | `O(B)` | `O(B)` |
| Pack and sort per case | `O(N log N)` | `O(N)` |
| Patience-sort search per case | `O(N log N)` | `O(N)` |
| Buffered output | `O(C)` | `O(1)` block |
| Total | `O(B + sum(N log N))` | `O(B + max N)` |

Here `B` denotes input bytes, `C` denotes test case count, and `N` denotes locations in a case.

Naive bipartite matching builds up to `N^2` edges and runs in `O(N^3)` worst-case time per case.
Takeaway: Dilworth's theorem reduces each case to `O(N log N)` time and fixed scratch arrays.
