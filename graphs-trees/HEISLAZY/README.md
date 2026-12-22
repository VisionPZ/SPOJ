# HEISLAZY — He is Lazy (SPOJ)

<https://www.spoj.com/problems/HEISLAZY/>

## Problem

Given a start point, a destination, and `N` catapults on a flat plane, compute the minimum walking distance from start to destination. Each catapult stands at `(CX, CY)` and launches you with zero walking cost to any point at Euclidean distance (straight-line distance) `F` from it.

Each test case starts with five integers `N`, `PX`, `PY`, `LX`, and `LY`, followed by `N` lines holding `CX`, `CY`, and `F`. Input ends at `-1 -1 -1 -1 -1`. Print one line per case rounded to two decimal places, rounding exact half-ties up.

The bounds from the statement:

| Item | Bound |
|---|---|
| Catapults `N` | `1 <= N <= 100` |
| Start and end coordinates | `1 <= PX, PY, LX, LY <= 10^9` |
| Judge time limit | `2355 ms` |
| Source byte limit | `50000 B` |

The small node count lets a dense shortest-path scan solve each case in microseconds.

The sample case:

```
1 10 10 20 10
11 10 9
1 20 10 10 10
11 10 9
2 1 1 12 1
3 1 6
8 1 5
1 12 12 1 1
6 6 9
5 10 10 1 1
3 3 7
8 3 7
8 8 7
3 8 7
5 5 5
-1 -1 -1 -1 -1
```

```
1.00
10.00
4.00
10.41
5.11
```

## Idea

Each catapult turns your jump into a ring of free landing spots, like stepping off a merry-go-round beside your next stop. You never aim at empty space.

Run array-based Dijkstra (shortest-path search without a heap) on the `N + 2` points at `O(N^2)` cost per case. Searching every circle angle wastes infinite choices when one straight-line formula gives the exact walk. This keeps the graph finite, exact, and tiny.

## Why It Works

Four facts turn the continuous plane into a graph with at most 102 nodes.

1. Any optimal trip only stops at the start, catapult centers, and the destination.
2. Launching from catapult `C` (range `F`) and walking to `T` costs `|d - F|`, for distance `d` between `C` and `T`.
3. Walking straight without launching costs `d`, so each directed edge from a catapult costs `min(d, |d - F|)`.
4. All edge weights are non-negative, so Dijkstra settles nodes in increasing order of minimum walking distance.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `nodeX`, `nodeY` | coordinates of start (`0`), catapults (`1..N`), and destination (`N + 1`) |
| `nodeStrength` | launch distance `F` for each catapult, and `0` for start and destination |
| `directDist` | straight-line distance `sqrt(dx^2 + dy^2)` between two nodes |
| `jumpDist` | `|distSq - F^2| / (directDist + F)` to avoid rounding loss near `directDist = F` |
| `minDist` | best walking distance found so far from the start to each node |

The difference-of-squares form keeps full precision even when coordinates reach `10^9` and `directDist` nearly equals `F`.

A script-traced worked example on the fifth sample case:

```
settle P(10,10) at dist 0.000000
settle C3(8,8) at dist 2.828427
settle C1(3,3) at dist 2.899495
settle C2(8,3) at dist 4.828427
settle C4(3,8) at dist 4.828427
settle L(1,1) at dist 5.108537
settle C5(5,5) at dist 5.585786
path: P -> C3 -> C2 -> L
  P(10,10, F=0) -> C3(8,8): d=2.828427, walk=2.828427
  C3(8,8, F=7) -> C2(8,3): d=5.000000, walk=2.000000
  C2(8,3, F=7) -> L(1,1): d=7.280110, walk=0.280110
total=5.108537, rounded=5.11
```

Launching from `C3` overshoots `C2` by `2.00`, then `C2` lands `0.28` short of `L` for a rounded total of `5.11`.

## Code

**Bulk input and signed scanner.** Reads stdin once and scans signed 64-bit integers by index.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc hasNextInt(data: string, pos: var int): bool =
  while pos < data.len:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      return true
    pos += 1
  return false

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    pos += 1
  var isNegative = false
  if pos < data.len:
    if data[pos] == '-':
      isNegative = true
      pos += 1
    elif data[pos] == '+':
      pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if isNegative:
    return -value
  return value
```

The scanner skips blank lines, tabs, and carriage returns while keeping the `-1` sentinel intact. It runs in one linear pass over input bytes with zero per-token allocation.

**Directed edge cost.** Computes the cheapest walk between two nodes with exact difference of squares.

```nim
proc edgeWalkDist(fromX, fromY, toX, toY, strength: int64): float64 =
  let deltaX = fromX - toX
  let deltaY = fromY - toY
  let absDeltaX = if deltaX < 0'i64: -deltaX else: deltaX
  let absDeltaY = if deltaY < 0'i64: -deltaY else: deltaY
  let withinSquareBound = absDeltaX <= squareSafeCoord and absDeltaY <= squareSafeCoord
  var distSq: int64 = 0'i64
  var directDist: float64
  if withinSquareBound:
    distSq = absDeltaX * absDeltaX + absDeltaY * absDeltaY
    directDist = sqrt(float64(distSq))
  else:
    directDist = hypot(float64(absDeltaX), float64(absDeltaY))
  if strength <= 0'i64:
    return directDist
  var jumpDist: float64
  if withinSquareBound and strength <= squareSafeStrength:
    let strengthSq = strength * strength
    let diffSq = if distSq >= strengthSq: distSq - strengthSq else: strengthSq - distSq
    jumpDist = float64(diffSq) / (directDist + float64(strength))
  else:
    jumpDist = abs(directDist - float64(strength))
  if jumpDist < directDist:
    return jumpDist
  return directDist
```

The bound check prevents 64-bit overflow while computing `distSq` and `strengthSq`. Falling back to `directDist` guarantees that a huge catapult never costs more than walking directly. Each call runs in `O(1)` time.

**Array-based Dijkstra.** Finds the shortest walk from start node `0` to destination `catapultCount + 1`.

```nim
proc shortestWalkDist(catapultCount: int): float64 =
  let targetIndex = catapultCount + 1
  minDist[0] = 0.0
  visited[0] = true
  for idx in 1..targetIndex:
    minDist[idx] = edgeWalkDist(nodeX[0], nodeY[0], nodeX[idx], nodeY[idx], 0'i64)
    visited[idx] = false
  for step in 1..targetIndex:
    var bestNode = -1
    var bestDist = infiniteDist
    for idx in 1..targetIndex:
      if not visited[idx] and minDist[idx] < bestDist:
        bestDist = minDist[idx]
        bestNode = idx
    if bestNode == -1 or bestNode == targetIndex:
      return bestDist
    visited[bestNode] = true
    let curX = nodeX[bestNode]
    let curY = nodeY[bestNode]
    let curStrength = nodeStrength[bestNode]
    for nextNode in 1..targetIndex:
      if not visited[nextNode]:
        let stepDist = edgeWalkDist(curX, curY, nodeX[nextNode], nodeY[nextNode], curStrength)
        let candDist = bestDist + stepDist
        if candDist < minDist[nextNode]:
          minDist[nextNode] = candDist
  return minDist[targetIndex]
```

Settling `bestNode` once relaxes each unvisited pair at most once and exits early at `targetIndex`. Static arrays avoid per-case allocation and keep memory fixed across all cases. The loop runs at most `targetIndex` steps, giving `O(N^2)` work per case.

**Half-up rounded output buffer.** Formats each answer to two decimal digits and flushes in 256 KiB blocks.

```nim
proc appendDistance(distance: float64) =
  let roundedCents = int64(floor(distance * 100.0 + 0.5))
  let wholePart = roundedCents div 100'i64
  let fracPart = roundedCents mod 100'i64
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10'i64:
    outputBuffer.add '0'
  outputBuffer.add $fracPart
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Adding `0.5` before `floor` rounds exact half-ties up without banker rounding. Padding `fracPart < 10` preserves trailing and leading zeros after the decimal point. Each line appends in `O(1)` amortized time.

## Complexity

The cost breakdown across all phases for `T` test cases with at most `N` catapults each:

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Graph solve | `O(N^2)` per case | `O(N)` fixed arrays |
| Output write | `O(output bytes)` | `O(1)` block buffer |

The fixed node arrays hold at most 102 entries regardless of how many test cases arrive.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input bytes + sum(N^2))` |
| Space | `O(input bytes + N)` |

A heap-based Dijkstra adds `O(log N)` overhead per edge on a dense graph where a flat array scan is faster and simpler. Dense array scanning keeps the solution compact, exact, and well inside the judge limit.
