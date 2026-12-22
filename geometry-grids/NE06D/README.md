# NE06D — Driving Direction (SPOJ)

<https://www.spoj.com/problems/NE06D/>

## Problem

A circular flying saucer of radius r flies between two points in a city of rectangular skyscrapers. The center may touch a building, but the disk may not overlap one. Find the shortest path for the center, or say that none exists.

Input holds several test cases until the end of the file. Each case is r and n, then xA yA xB yB for start and finish, then n lines x1 y1 x2 y2 for the skyscrapers. Output one line per case: `no solution`, or the shortest distance with at least six decimals.

| Item | Bound |
|---|---|
| Test cases | until end of input |
| Saucer radius | 1 to 100 |
| Skyscrapers | 0 to 30 per case |
| Coordinates | -1000 to 1000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
1 3
2 7 7 1
3 2 6 4
7 5 9 8
1 8 5 9
2 4
0 0 5 6
8 3 10 6
5 9 9 10
1 4 2 8
3 1 5 3
1 2
0 5 10 5
2 2 4 5
6 5 8 8
```

The sample output:

```
10.570796
no solution
11.652892
```

## Idea

The saucer is a disk, so grow every building by r and shrink the saucer to a point. Each rectangle becomes a rounded rectangle, and the center now moves as a point that may touch but not enter them.

The picture is a rubber band stretched between two pins around furniture: it pulls tight, runs straight across open floor, and bends only where it wraps something. So the shortest route is a chain of straight pieces and boundary pieces, and every bend sits at a tangency.

The graph that captures this has nodes at all tangent points: start and finish, contacts from a point to a corner circle, and common tangents between pairs of corner circles. Edges are collision-free straight segments plus the boundary arcs and side runs between contacts. A heap Dijkstra then picks the shortest chain.

One edge costs one collision test against n rectangles, so the build is O(n^3) and the search is O(n^2 log n). A grid search would be O(area) and approximate; this graph is exact.

The takeaway: inflate the obstacles first, then the shortest path bends only at tangencies.

## Why It Works

1. Growing each building by r turns "disk misses rectangle" into "center misses rounded rectangle". Touching the grown shape means touching the original building, which is allowed.
2. Between two wraps the path is straight. A straight piece of a shortest path must leave and meet a smooth boundary tangentially, or a short cut exists near the contact.
3. A bend therefore happens only where a straight piece is tangent to a corner circle, and those points are exactly the graph nodes.
4. While the path follows a building it must be an arc or a side run between two contacts, and those are the boundary edges of the graph.
5. Every legal taut route is a path in the graph, so Dijkstra returns the shortest one. If the finish is unreachable, no route exists.

The main terms:

| Term | Meaning |
|---|---|
| `radius` | saucer radius r |
| `Arc` | quarter circle at one rectangle corner |
| `tryTangent` | one candidate straight contact between two corner circles |
| `arcBlocked` | angular pieces of an arc covered by another inflated building |
| `intervalBlocked` | true when a covered piece sits between two contacts |

A script run on a small case gives these pieces:

```
case: r = 1, box (0,0)-(2,2), start (-1,0), finish (3,0)
quarter arc at the bottom-left corner   pi/2 = 1.570796
bottom side                            2.0  = 2.000000
quarter arc at the bottom-right corner  pi/2 = 1.570796
total                                  pi + 2 = 5.141593
```

Start and finish touch the grown box, so the band hugs the boundary and the answer is exactly pi + 2. With no building at all, the trip from (0,0) to (3,4) is the plain 3-4-5 triangle, 5.000000.

## Code

**Token scanner.** All input is read once into one buffer and walked by index.

```nim
proc skipSpace(data: string, pos: var int) =
  while pos < data.len and data[pos] <= ' ':
    inc pos

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    inc pos
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (int(data[pos]) - 48)
    inc pos
  if negative:
    return -value
  return value
```

The sign branch keeps negative coordinates intact; a digits-only scanner would flip them positive. The walk is one pass with no per-token allocation.

**Distance from a point to a building.** This is the clearance test behind every collision check.

```nim
proc pointRectDistance(px, py: float, rect: Rect): float =
  var dx = 0.0
  if px < rect.x1: dx = rect.x1 - px
  elif px > rect.x2: dx = px - rect.x2
  var dy = 0.0
  if py < rect.y1: dy = rect.y1 - py
  elif py > rect.y2: dy = py - rect.y2
  return sqrt(dx * dx + dy * dy)
```

Each axis contributes only the overshoot past the rectangle, and zero inside its slab. The disk touches a building exactly when this equals r.

**Tangents between two corner circles.** Four candidates per pair, tried in turn.

```nim
proc addCircleCircleTangents(arcI, arcJ: int) =
  let arcA = arcs[arcI]
  let arcB = arcs[arcJ]
  let dx = arcB.cx - arcA.cx
  let dy = arcB.cy - arcA.cy
  let dist = sqrt(dx * dx + dy * dy)
  if dist < 1.0e-12: return
  let ux = dx / dist
  let uy = dy / dist
  let px = -uy
  let py = ux
  for sign in [-1.0, 1.0]:
    let nx = sign * px
    let ny = sign * py
    tryTangent(arcI, arcA.cx + radius * nx, arcA.cy + radius * ny,
               arcJ, arcB.cx + radius * nx, arcB.cy + radius * ny)
  if dist >= 2.0 * radius - distanceEpsilon:
    let ratio = 2.0 * radius / dist
    let spread = sqrt(max(0.0, 1.0 - ratio * ratio))
    for sign in [-1.0, 1.0]:
      let nx = ratio * ux + sign * spread * px
      let ny = ratio * uy + sign * spread * py
      tryTangent(arcI, arcA.cx + radius * nx, arcA.cy + radius * ny,
                 arcJ, arcB.cx - radius * nx, arcB.cy - radius * ny)
```

External tangents run parallel to the center line. Internal ones exist only when the centers are at least 2r apart, and they are the pieces that squeeze through a narrow gap. `tryTangent` keeps a contact only when it lands on the quarter arc and the segment is clear.

**Stitching one arc.** After all contacts exist, sort them by angle and join neighbours.

```nim
  for arcIndex in 0 ..< arcs.len:
    var sorted = arcEntries[arcIndex]
    if sorted.len < 2: continue
    sort(sorted, compareEntries)
    for index in 0 ..< sorted.len - 1:
      let lo = sorted[index]
      let hi = sorted[index + 1]
      if hi.angle - lo.angle > 0.0:
        if not intervalBlocked(arcIndex, lo.angle, hi.angle):
          addEdge(lo.nodeId, hi.nodeId, radius * (hi.angle - lo.angle))
      else:
        addEdge(lo.nodeId, hi.nodeId, 0.0)
```

The weight `radius * (hi.angle - lo.angle)` is the arc length. A covered piece between two contacts blocks the edge, because the boundary there lies inside another grown building.

**Answer line.** The search returns a sentinel when the finish is unreachable.

```nim
  if answer >= infiniteDistance * 0.5:
    outputBuffer.add "no solution\n"
  else:
    outputBuffer.add formatFloat(answer, ffDecimal, 6)
    outputBuffer.add '\n'
```

Otherwise the value is rounded to six decimals. Lines collect in one buffer and flush in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Build arcs and covered pieces | O(n^2) | O(n^2) |
| Build tangent and boundary edges | O(n^3) | O(n^2) |
| Heap Dijkstra | O(n^2 log n) | O(n^2) |

Big O: time O(n^3) per test case, space O(n^2), with n at most 30. The O(n^3) term comes from checking each of the O(n^2) candidate edges against all n buildings. A grid search would cost O(area) and still only approximate the answer.
