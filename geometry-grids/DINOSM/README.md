# DINOSM — Dinosaur Menace (SPOJ)

<https://www.spoj.com/problems/DINOSM/>

## Problem

Jeff must reach the northeast corner of a rectangular lab from the southwest corner. Dinosaurs stand at fixed points inside the lab. He wants the path that keeps the largest possible distance from the nearest dinosaur, and the task is to report that distance.

In plain words: given a rectangle and a set of points, find the widest corridor between two opposite corners.

Input: several test cases. Each case starts with N W H, then N lines with X Y. The line -1 -1 -1 ends the input.

Output: one line per test case with the answer to three decimals, rounded half up.

| Item | Bound |
|---|---|
| Dinosaurs per case | 1 to 300 |
| Width and height | 2 to 1000000 |
| Dinosaur coordinates | 1 <= X <= W-1, 1 <= Y <= H-1 |
| Judge limit | 1.179 s, 1536 MB, 50000 B source |

The statement sample:

```
1 2 2
1 1
3 5 4
1 3
4 1
1 2
2 5 4
1 3
4 1
-1 -1 -1
```

Its expected output:

```
1.000
1.581
1.803
```

The middle case is decided by a chain that mixes wall contacts and a dinosaur pair.

## Idea

Think of each dinosaur as a puddle that grows with the allowed clearance. At clearance d every dinosaur covers a disk of radius d. Jeff can still cross while no connected group of puddles joins the walls on his two sides. The first level where such a group joins them is the answer, like water rising in a maze until the exit is sealed.

The algorithm is a minimax shortest path, also called a bottleneck path. Each dinosaur and each wall is a node. Two dinosaurs are linked with weight half their distance, and a dinosaur is linked to a wall with the wall distance. The answer is the smallest possible maximum edge on any route from the left-or-top wall group to the bottom-or-right wall group. A variant of Dijkstra's algorithm that keeps the maximum edge instead of the sum finds it in `O(N^2)` per test case.

A binary search on d with a union-find check also works. It repeats the whole connectivity pass per bit of precision and then needs exact rounding. Checking only each dinosaur's nearest wall fails, because the best chain can pass through several dinosaurs.

The takeaway: the geometric question becomes one bottleneck path on a small weighted graph.

## Why It Works

1. A path between the corners exists at clearance d exactly when no connected cluster of radius-d disks joins the two boundary arcs. Arc A is the left plus top side, arc B is the bottom plus right side.
2. A cluster that joins A and B, together with one boundary arc, encloses one corner. Any curve between the corners must cross that cluster.
3. Without such a cluster, the free space still connects the corners. A walk can slide along the boundary and between separate clusters.
4. Two disks touch when d is half the distance between their centers. A disk touches a wall when d is the distance from its center to that wall.
5. So the answer is the smallest d where A and B become connected, which is the bottleneck value.
6. That value is one edge weight. It is either an integer wall distance or half the square root of an integer.

| Term | Value |
|---|---|
| Two dinosaurs | half the Euclidean distance |
| Dinosaur and wall | perpendicular distance, an integer |
| Answer | smallest d that connects A and B |

The rounded output needs care. When the value is the square root of k over 2, the code calls `integerSqrt` on a million times k, adds one, and halves. That is an exact integer formula, so the half-up rule never depends on floating point.

A script trace of the middle sample case shows the merges in increasing radius order:

```
case 3 5 4 with dinosaurs (1,3) (4,1) (1,2)
edge          radius  merge
P1-P3          0.500  merged cluster -
P1-left        1.000  merged cluster A
P1-top         1.000  merged cluster A
P2-bottom      1.000  merged cluster B
P2-right       1.000  merged cluster B
P3-left        1.000  already in A
P2-P3          1.581  A meets B -> answer 1.581
```

The chain that seals the lab is P2-P3 at 1.581, after both ends already touch their walls.

## Code

The input scanner reads the whole stream once and skips any separator. It also accepts the minus sign of the sentinel.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
        (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var negative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    negative = true
    inc scanPos
```

The `Clearance` type stores a value exactly, as either an integer or the square root of an integer.

```nim
type
  Clearance = object
    kind: int
    amount: int64
```

The comparison keeps every decision in exact integer arithmetic.

```nim
proc compareClearance(first, second: Clearance): int =
  if first.kind == second.kind:
    if first.amount < second.amount:
      return -1
    if first.amount > second.amount:
      return 1
    return 0
  if first.kind == integerKind:
    let doubled = 2 * first.amount
    let squared = doubled * doubled
    if squared < second.amount:
      return -1
    if squared > second.amount:
      return 1
    return 0
  return -compareClearance(second, first)
```

Each round picks the reachable node with the smallest clearance, then stops as soon as a target wall is picked.

```nim
  for _ in 0..<nodeCount:
    var chosen = -1
    for node in 0..<nodeCount:
      if not visited[node] and best[node].kind != infiniteKind:
        if chosen < 0 or compareClearance(best[node], best[chosen]) < 0:
          chosen = node
    if chosen < 0:
      break
    visited[chosen] = true
    if chosen == bottomWall or chosen == rightWall:
      answer = best[chosen]
      break
```

Relaxing an edge takes the maximum of the path so far and the edge weight. Dinosaur pairs use squared distance, wall pairs use the plain distance.

```nim
      if chosen < dinosaurCount and node < dinosaurCount:
        let dx = int64(xs[chosen] - xs[node])
        let dy = int64(ys[chosen] - ys[node])
        weight = Clearance(kind: rootKind, amount: dx * dx + dy * dy)
      elif chosen < dinosaurCount or node < dinosaurCount:
        var dinosaur = chosen
        var wall = node
        if node < dinosaurCount:
          dinosaur = node
          wall = chosen
```

The final value is printed through the exact thousandths formula.

```nim
  var thousandths: int64
  if answer.kind == integerKind:
    thousandths = answer.amount * 1000
  else:
    thousandths = (integerSqrt(1000000 * answer.amount) + 1) div 2
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | `O(input bytes)` | `O(input bytes)` |
| One test case | `O(N^2)` | `O(N)` |
| Format answer | `O(1)` | `O(1)` |

| Measure | Big O |
|---|---|
| Time | `O(input bytes + sum of N^2)` |
| Space | `O(input bytes + N)` |

The graph has N+4 nodes and the selection loop scans all of them N+4 times, so one case costs `O(N^2)`. A floating-point binary search over the same graph would cost the same per check but repeat it dozens of times.
