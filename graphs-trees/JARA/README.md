# JARA — Jara's Legacy (SPOJ)

https://www.spoj.com/problems/JARA/

## Problem

Fence segments divide the plane. The area is free when any two points off the fences can be joined by a path that crosses no fence. Cutting a fence removes a contiguous piece of it but keeps its two endpoints. The task is the smallest number of fences to cut so the whole area becomes free.

Input: several test cases. Each case starts with a line holding N, then N lines with
four integers X0 Y0 X1 Y1 for one fence. A line with -1 ends the input.
Output: one line per test case with the minimum number of cuts.

| item | value |
|---|---|
| fences per case | 1 to 100000 |
| coordinates | -10000 to 10000 |
| time limit | 4.548 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```
9
-50 0 0 0
0 0 50 0
-50 0 0 50
0 50 50 0
-50 0 0 -50
0 -50 50 0
0 0 0 -50
0 -50 50 -50
50 -50 50 0
2
0 1 2 3
0 0 2 2
-1
```

Sample output:

```
4
0
```

## Idea

The trick: a loop of fences seals off the region inside it, and a layout with no loop seals nothing. Cutting fences until no loop is left is like snipping the links of a chain, one ring at a time.

Model the fences as edges of a graph whose vertices are fence endpoints. The number of independent loops is the cycle rank, E - V + C, for E fences, V distinct endpoints and C connected pieces. Union-find counts it directly. A fence that joins two endpoints already in one piece closes a loop and must be cut. Every other fence merges two pieces and stays.

The cost is near O(1) per fence for union-find, after O(log N) to find a compressed endpoint. A naive solver would try every subset of fences to cut, which is exponential.

## Why It Works

1. A closed loop of fences separates its inside from its outside, so the area cannot be free.
2. A fence layout with no loop (a forest) leaves the plane connected, so the area is free.
3. One cut removes a contiguous stretch of one fence. Its endpoints stay, and a single point does not separate the plane, so one cut breaks at most one independent loop.
4. The cycle rank counts independent loops, so E - V + C cuts are necessary and enough.

| term | meaning | sample case 1 |
|---|---|---|
| E | fences in the case | 9 |
| V | distinct endpoints | 6 |
| C | connected pieces | 1 |
| E - V + C | fences to cut | 4 |

The oracle prints these numbers for four small inputs.

| input | E | V | C | E - V + C |
|---|---|---|---|---|
| sample case 1 | 9 | 6 | 1 | 4 |
| sample case 2 | 2 | 4 | 2 | 0 |
| triangle | 3 | 3 | 1 | 1 |
| two copies of one fence | 2 | 2 | 1 | 1 |

Each extra fence inside an existing loop raises the answer by one, and separate trees need nothing.

## Code

Bulk input: one buffer, read once.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```nim

Every line is appended with a newline, so the scanner sees one stream. The cost is one pass over the input bytes.

Signed scanner: coordinates and the -1 terminator keep their sign.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```nim

The sign branch keeps negative coordinates and the -1 sentinel intact. Digit values come from the character code minus the code of zero. No token objects are allocated.

Endpoint compression by sorting.

```nim
  sortedKeys.setLen(pointCount)
  for index in 0..<pointCount:
    sortedKeys[index] = endpointKeys[index]
  sort(sortedKeys, cmp[int])
  vertexCount = 0
  for index in 0..<pointCount:
    if index == 0 or sortedKeys[index] != sortedKeys[index - 1]:
      sortedKeys[vertexCount] = sortedKeys[index]
      inc vertexCount
  sortedKeys.setLen(vertexCount)
```nim

Each endpoint is packed into one integer key before the sort. After the sort, equal keys sit side by side and collapse to one vertex. The cost is O(V log V) per case.

Union-find with path halving and union by size.

```nim
proc findRoot(index: int): int =
  var current = index
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current
```nim

Path halving points each node at its grandparent, which flattens the tree. Union by size keeps the depth logarithmic, so each fence costs almost constant time.

Counting loop-closing fences.

```nim
  var treeEdges = 0
  for edgeIndex in 0..<fenceCount:
    if unite(vertexIndex(endpointKeys[edgeIndex * 2]), vertexIndex(endpointKeys[edgeIndex * 2 + 1])):
      inc treeEdges
  emit(fenceCount - treeEdges)
```nim

A successful union merges two pieces, so the fence is a tree edge. A failed union closes a loop, so it costs one cut. The answer is fences minus tree edges, the cycle rank.

Output buffering.

```nim
proc emit(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```nim

Answers collect in one buffer. The buffer flushes in 256 KiB blocks, so writes stay rare.

## Complexity

| phase | time | space |
|---|---|---|
| read and scan input | O(input bytes) | O(input bytes) |
| sort endpoints per case | O(V log V) | O(V) |
| union-find per case | O(E α(V)) | O(V) |
| output | O(test cases) | O(flush block) |

Per case the total is O(E log E) time and O(E) memory, written as Big O. A naive subset search over cuts is O(2^E), so the graph view is what makes the limit reachable.
