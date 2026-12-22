# ENEM — Enemies (SPOJ)

<https://www.spoj.com/problems/ENEM/>

## Problem

Fighters gather for a park meeting, and some pairs are enemies. A fighter will fight only when every enemy stands on the opposite side. If even one fighter refuses, the meeting is canceled.

Each fighter fights at most one enemy at a time while other enemies wait. One police officer stops one active fight pair. Find whether the meeting happens, and if so, the minimum number of officers needed at any moment.

Each test case starts with `F` (fighters) and `R` (enemy pairs), followed by `R` lines of `A B`. Input ends with `0 0`. Print the minimum officer count or `The meeting will be canceled`.

| Item | Bound |
|---|---|
| Fighters `F` | `1 <= F <= 60` |
| Relationships `R` | `1 <= R <= 1770` |
| Vertex labels `A`, `B` | `0 <= A, B <= F - 1` |
| Judge limit | 1000 ms, 50000 B source, 1536 MB |

The sample input and output:

```
4 4
0 2
0 3
1 2
1 3
6 7
0 2
0 3
0 4
0 5
1 2
1 3
1 4
3 3
0 1
1 2
2 0
0 0
```

```
2
2
The meeting will be canceled
```

## Idea

Model fighters as vertices and enemy relationships as undirected edges. Placing every enemy on the opposite side means coloring the graph with two colors and zero same-color edges. That holds exactly when the graph is bipartite.

If any component contains an odd cycle, no valid two-sided layout exists, so print `The meeting will be canceled`. Isolated vertices have no enemies and fit on either side without affecting the answer.

When the graph is bipartite, each active moment forms a matching because no fighter fights twice at once. One officer handles one active pair, so the minimum officer count equals the maximum bipartite matching size. By Kőnig's theorem, that also equals the minimum vertex cover size.

Because `F <= 60`, every vertex's neighbor set fits in one 64-bit integer (`uint64`). A bitmask breadth-first search checks bipartiteness and partitions vertices into two sides. Putting the smaller side on the left keeps at most 30 left vertices for greedy matching followed by bitmask augmenting-path DFS.

## Why It Works

Four facts guarantee correctness for every legal graph.

1. **Exact two-side condition.** A two-coloring assigns every edge to opposite sides if and only if no odd cycle exists. Checking every unvisited component handles disconnected graphs.
2. **Simultaneous fights are matchings.** At any instant, each fighter joins at most one fight pair. Therefore the largest set of simultaneous fights is a maximum matching.
3. **Kőnig's theorem equivalence.** In any bipartite graph, maximum matching size equals minimum vertex cover size. Placing one officer per vertex in a minimum cover blocks every enemy pair as well.
4. **Bitmask augmenting paths.** For `F <= 60`, `1'u64 shl v` represents every vertex without overflow. Each DFS call visits every right vertex at most once via `visitedRightMask`, so it finds an augmenting path whenever one exists.

Sample trace:

```
Case 1 (F=4, R=4): sides {0, 1} and {2, 3} -> bipartite, max matching 2
Case 2 (F=6, R=7): sides {0, 1} and {2, 3, 4, 5} -> bipartite, max matching 2
Case 3 (F=3, R=3): edge 1-2 links same-color vertices -> canceled
```

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushThreshold = 1 shl 18
  readChunkSize = 1 shl 18
  maxFighters = 60
  canceledText = "The meeting will be canceled\n"

var
  inputData = ""
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushThreshold + 64)
  digitScratch: array[24, char]
  adjacency: array[maxFighters, uint64]
  sideMask: array[2, uint64]
  bfsQueue: array[maxFighters, int]
  leftNodes: array[maxFighters, int]
  matchRight: array[maxFighters, int]
  visitedRightMask: uint64
  freeRightMask: uint64

proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkSize)
    let got = stdin.readBuffer(addr inputData[totalRead], readChunkSize)
    totalRead += got
    if got < readChunkSize:
      break
  inputData.setLen(totalRead)
  inputLength = totalRead

proc readNextInt(value: var int): bool =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= inputLength:
    return false
  var acc = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < 48 or code > 57:
      break
    acc = acc * 10 + (code - 48)
    scanPos += 1
  value = acc
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendCanceled() =
  for ch in canceledText:
    outputBuffer.add(ch)
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc appendIntLine(value: int) =
  var remaining = value
  var digitCount = 0
  if remaining == 0:
    outputBuffer.add('0')
  else:
    while remaining > 0:
      let q = remaining div 10
      let r = remaining - q * 10
      digitScratch[digitCount] = char(48 + r)
      digitCount += 1
      remaining = q
    while digitCount > 0:
      digitCount -= 1
      outputBuffer.add(digitScratch[digitCount])
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc lowestBitIndex(singleBit: uint64): int =
  var idx = 0
  var bits = singleBit
  if (bits and 0x00000000FFFFFFFF'u64) == 0'u64:
    idx += 32
    bits = bits shr 32
  if (bits and 0x000000000000FFFF'u64) == 0'u64:
    idx += 16
    bits = bits shr 16
  if (bits and 0x00000000000000FF'u64) == 0'u64:
    idx += 8
    bits = bits shr 8
  if (bits and 0x000000000000000F'u64) == 0'u64:
    idx += 4
    bits = bits shr 4
  if (bits and 0x0000000000000003'u64) == 0'u64:
    idx += 2
    bits = bits shr 2
  if (bits and 0x0000000000000001'u64) == 0'u64:
    idx += 1
  return idx

proc countBits(mask: uint64): int =
  var bits = mask
  var total = 0
  while bits != 0'u64:
    bits = bits and (bits - 1'u64)
    total += 1
  return total

proc tryAugment(leftVertex: int): bool =
  var direct = adjacency[leftVertex] and freeRightMask
  if direct != 0'u64:
    let low = direct and (0'u64 - direct)
    let rightVertex = lowestBitIndex(low)
    freeRightMask = freeRightMask xor low
    visitedRightMask = visitedRightMask or low
    matchRight[rightVertex] = leftVertex
    return true
  var candidates = adjacency[leftVertex] and (not visitedRightMask)
  while candidates != 0'u64:
    let low = candidates and (0'u64 - candidates)
    candidates = candidates xor low
    if (visitedRightMask and low) != 0'u64:
      continue
    visitedRightMask = visitedRightMask or low
    let rightVertex = lowestBitIndex(low)
    if tryAugment(matchRight[rightVertex]):
      matchRight[rightVertex] = leftVertex
      return true
  return false

proc solveCase(fighterCount: int, relationCount: int) =
  for i in 0 ..< fighterCount:
    adjacency[i] = 0'u64
    matchRight[i] = -1
  var isBipartite = true
  for i in 0 ..< relationCount:
    var a = 0
    var b = 0
    if not readNextInt(a):
      return
    if not readNextInt(b):
      return
    if a == b:
      isBipartite = false
    let bitA = 1'u64 shl a
    let bitB = 1'u64 shl b
    adjacency[a] = adjacency[a] or bitB
    adjacency[b] = adjacency[b] or bitA
  if not isBipartite:
    appendCanceled()
    return
  sideMask[0] = 0'u64
  sideMask[1] = 0'u64
  var visitedMask = 0'u64
  for start in 0 ..< fighterCount:
    let startBit = 1'u64 shl start
    if (visitedMask and startBit) != 0'u64:
      continue
    if adjacency[start] == 0'u64:
      visitedMask = visitedMask or startBit
      continue
    var head = 0
    var tail = 0
    bfsQueue[tail] = start
    tail += 1
    visitedMask = visitedMask or startBit
    sideMask[0] = sideMask[0] or startBit
    while head < tail:
      let node = bfsQueue[head]
      head += 1
      let nodeBit = 1'u64 shl node
      let nodeSide = (if (sideMask[0] and nodeBit) != 0'u64: 0 else: 1)
      let otherSide = 1 - nodeSide
      let neighbors = adjacency[node]
      if (neighbors and sideMask[nodeSide]) != 0'u64:
        isBipartite = false
        break
      var unvisited = neighbors and (not visitedMask)
      while unvisited != 0'u64:
        let low = unvisited and (0'u64 - unvisited)
        unvisited = unvisited xor low
        visitedMask = visitedMask or low
        sideMask[otherSide] = sideMask[otherSide] or low
        bfsQueue[tail] = lowestBitIndex(low)
        tail += 1
    if not isBipartite:
      break
  if not isBipartite:
    appendCanceled()
    return
  var leftMask = sideMask[0]
  var rightMask = sideMask[1]
  if countBits(leftMask) > countBits(rightMask):
    let tmp = leftMask
    leftMask = rightMask
    rightMask = tmp
  var leftCount = 0
  var iterMask = leftMask
  while iterMask != 0'u64:
    let low = iterMask and (0'u64 - iterMask)
    iterMask = iterMask xor low
    leftNodes[leftCount] = lowestBitIndex(low)
    leftCount += 1
  freeRightMask = rightMask
  var matched = 0
  var remainingCount = 0
  for i in 0 ..< leftCount:
    let leftVertex = leftNodes[i]
    let direct = adjacency[leftVertex] and freeRightMask
    if direct != 0'u64:
      let low = direct and (0'u64 - direct)
      let rightVertex = lowestBitIndex(low)
      freeRightMask = freeRightMask xor low
      matchRight[rightVertex] = leftVertex
      matched += 1
    else:
      leftNodes[remainingCount] = leftVertex
      remainingCount += 1
  for i in 0 ..< remainingCount:
    visitedRightMask = 0'u64
    if tryAugment(leftNodes[i]):
      matched += 1
  appendIntLine(matched)

proc main() =
  loadInput()
  var fighterCount = 0
  var relationCount = 0
  while readNextInt(fighterCount) and readNextInt(relationCount):
    if fighterCount == 0 and relationCount == 0:
      break
    solveCase(fighterCount, relationCount)
  flushOutput()

main()
```

## Complexity

Let `F` be the fighter count, `R` the enemy pair count, and `L <= F / 2` the smaller bipartition side.

- **Time per test case:** `O(F + R)` for reading and bitmask BFS two-coloring, plus `O(L * R)` worst-case for bitmask augmenting-path matching. Because each neighbor set fits in one `uint64`, bit operations keep the constant tiny.
- **Space:** `O(F)` working arrays for adjacency masks, BFS queue, and matching state, plus input and output buffers.
