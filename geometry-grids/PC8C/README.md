# PC8C — Cave Crisis (SPOJ)

<https://www.spoj.com/problems/PC8C/>

## Problem

A round robot of radius r sits at (0, 0) inside a horizontal tunnel of width w, between the lines y = w/2 and y = -w/2. It must roll to the exit past x = 1000 without overlapping the polygonal debris. For each test case, find the largest radius r > 0 that still allows a path, or print `impossible`.

The input holds several test cases. Each starts with the even width w and the obstacle count N. Then N lines follow, each with a vertex count and that many counter-clockwise vertex pairs. The line `0 0` ends the input. The output is one line per case: the radius with two decimals, or `impossible`.

| Item | Bound |
|---|---|
| Tunnel width w | even, 2 to 1000 |
| Obstacles N | 0 to 100 |
| Polygon vertices | 3 to 10 |
| Coordinates | x in 0..1000, y in -w/2..w/2 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The width sets the scale and the obstacle count sets the work.

Sample input:

```
6 2
4 2 -1 4 -1 4 1 2 1
3 3 0 6 -1 6 1
8 2
3 1 -1 4 -1 4 4
3 3 -4 6 1 3 1
10 7
4 0 5 4 2 5 3 4 5
3 4 -5 9 -5 9 0
4 8 -5 11 -5 11 -2 8 -2
3 8 3 16 1 11 5
4 21 -5 23 -3 20 -2 15 -4
3 22 3 26 -1 28 0
3 24 0 29 4 25 3
0 0
```

Sample output:

```
1.00
impossible
1.33
```

## Idea

Picture the debris and the two walls as islands and shores. The robot slips through as long as no chain of islands bridges the shore to shore. A gap of size g passes the disk when its diameter fits, so 2r ≤ g. Each pair of shapes therefore connects at radius (their distance)/2. The answer is the smallest radius at which the top wall connects to the bottom wall, which is a minimum-bottleneck path.

The program precomputes every pairwise distance once. Then a Dijkstra-style minimax search grows from the top wall node. Each edge costs (gap)/2 and a path costs its largest edge. A path cost is the radius at which that chain blocks the tunnel, so the best path is the smallest blocking radius. The start clearance and the half width also cap the answer.

A binary search over r with a union-find check would repeat that check about fifty times. The exact minimax search needs one pass over the N+2 nodes.

## Why It Works

1. A disk of radius r passes between two shapes exactly when their gap g satisfies 2r ≤ g, because the full diameter must fit.
2. The same rule holds for a wall: the center stays r from the wall, so the free gap is g - 2r.
3. A connected chain of debris from the top wall to the bottom wall separates the start from the exit, by the Jordan curve idea.
4. If no such chain exists, the free space still links the start to the right exit.
5. So the tunnel first closes at the smallest r where top and bottom become connected.
6. The robot also needs r ≤ w/2 and r ≤ distance from (0,0) to the nearest debris.

| Term | Meaning |
|---|---|
| `weights[first * nodeCount + second]` | radius at which two nodes touch |
| `bestTo[node]` | smallest bottleneck radius from the top node |
| `barrier` | `bestTo[bottomIndex]`, the blocking radius |
| `startDistance` | clearance from (0,0) to the nearest polygon |

The table names the quantities in the search.

A script trace of the first sample case:

```
case 1: tunnel width 6
  obstacle 0-1       gap  0.00  connects at radius  0.00
  obstacle 0-bottom  gap  2.00  connects at radius  1.00
  obstacle 0-top     gap  2.00  connects at radius  1.00
  obstacle 1-bottom  gap  2.00  connects at radius  1.00
  obstacle 1-top     gap  2.00  connects at radius  1.00
  top-bottom         gap  6.00  connects at radius  3.00
smallest bottleneck, edges taken in increasing order:
  radius  0.00  obstacle 0-1       joined
  radius  1.00  obstacle 0-bottom  joined
  radius  1.00  obstacle 0-top     joined
barrier radius 1.00, start clearance 2.00, answer 1.00
```

The two debris pieces already touch, and at radius 1.00 they bridge to both walls. That matches the sample answer 1.00.

## Code

**Integer scanner.** One pass over the buffered input.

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
```

The sign branch keeps the negative y coordinates intact. Each byte is scanned once.

**Segment gap.** The distance between two edges, zero when they cross.

```nim
proc segmentDistance(ax, ay, bx, by, cx, cy, dx, dy: int): float =
  if segmentsIntersect(ax, ay, bx, by, cx, cy, dx, dy):
    return 0.0
  var smallestGap = pointSegmentDistance(ax, ay, cx, cy, dx, dy)
  let fromSecondEnd = pointSegmentDistance(bx, by, cx, cy, dx, dy)
  if fromSecondEnd < smallestGap: smallestGap = fromSecondEnd
  let fromThirdEnd = pointSegmentDistance(cx, cy, ax, ay, bx, by)
  if fromThirdEnd < smallestGap: smallestGap = fromThirdEnd
  let fromFourthEnd = pointSegmentDistance(dx, dy, ax, ay, bx, by)
  if fromFourthEnd < smallestGap: smallestGap = fromFourthEnd
  smallestGap
```

A crossing pair returns zero at once; otherwise the four endpoint projections cover the gap.

**Polygon gap.** The smallest edge-to-edge gap over all pairs.

```nim
proc polygonDistance(first, second: seq[Point]): float =
  var smallestGap = bigDistance
  let firstCount = first.len
  let secondCount = second.len
  for firstIndex in 0..<firstCount:
    let firstStart = first[firstIndex]
    let firstEnd = first[(firstIndex + 1) mod firstCount]
    for secondIndex in 0..<secondCount:
      let secondStart = second[secondIndex]
      let secondEnd = second[(secondIndex + 1) mod secondCount]
      let gap = segmentDistance(firstStart.x, firstStart.y, firstEnd.x, firstEnd.y,
                                secondStart.x, secondStart.y, secondEnd.x, secondEnd.y)
      if gap < smallestGap: smallestGap = gap
  smallestGap
```

Two 10-vertex polygons cost about 100 edge checks. The modulo wraps the last edge back to the first vertex.

**Edge weights.** Distance to a wall is the vertical gap.

```nim
      let toTop = (halfWidth - float(topMost[first])) / 2.0
      let toBottom = (float(bottomMost[first]) + halfWidth) / 2.0
      weights[first * nodeCount + topIndex] = toTop
      weights[topIndex * nodeCount + first] = toTop
      weights[first * nodeCount + bottomIndex] = toBottom
      weights[bottomIndex * nodeCount + first] = toBottom
```

The highest and lowest vertex give the distance to each wall. Every weight is half the gap.

**Minimax search.** Grow the reached set by the smallest current radius.

```nim
      for next in 0..<nodeCount:
        if not visited[next]:
          let edge = weights[current * nodeCount + next]
          let candidate = max(bestTo[current], edge)
          if candidate < bestTo[next]:
            bestTo[next] = candidate
```

The outer loop picks the unvisited node with the smallest bottleneck, then relaxes its neighbors. It runs N+2 rounds.

**Answer.** The blocking radius and the start clearance.

```nim
    let barrier = bestTo[bottomIndex]
    let answer = min(barrier, startDistance)
    appendAnswer(answer, barrier > 0.0)
```

The `barrier > 0.0` check prints `impossible` when top and bottom already touch.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Pairwise gaps | O(N^2 * V^2) | O(N^2) |
| Minimax search | O(N^2) | O(N^2) |
| Output | O(cases) | O(cases) |

Here V ≤ 10 is the vertex count, and the pairwise gap table dominates.

| Measure | Big O |
|---|---|
| Time | O(cases * N^2 * V^2) |
| Space | O(N^2) |

Re-running the geometry inside a binary search would multiply the work by about fifty.
