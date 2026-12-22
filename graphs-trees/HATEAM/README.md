# HATEAM — Football Team (SPOJ)

<https://www.spoj.com/problems/HATEAM/>

## Problem

Players stand at points on rows of a grid. Two players must wear different colors when one is the nearest player to the right of the other in the other's row. The rows of the two players must be at most one apart. The task is the minimum number of colors, which is the chromatic number of that neighbor graph.

Input: T test cases, each starting with N and followed by N lines `x y`. All x values differ. Output: `Case #X: c` per case.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Players N | 1 to 1000 |
| Coordinate x | 1 to 1000, all different |
| Coordinate y | 1 to 30 in the large set |
| Judge limit | 5 s, 1536 MB, 50000 B source |

The sample input:

```
3
3
10 10
8 15
12 7
5
1 1
2 1
3 1
4 1
5 1
3
1 1
2 2
3 1
```

The sample output:

```
Case #1: 1
Case #2: 2
Case #3: 3
```

## Idea

The players form a planar graph drawn with straight edges. Four colors always suffice, and only three questions matter: is there an edge, is there a triangle, and is there an odd ring of triangles. In plain words, a player walled in by triangles forces a fourth color exactly when that wall has an odd number of sides.

The program builds every edge with a rightward nearest-neighbor sweep. Union-find then detects a cycle, and a triangle exists exactly when a cycle does. Last, it walks the neighbors of each odd-degree player in angular order and checks that consecutive ones are joined. The cost is O(N log N) per case.

Trying all colorings costs O(4^N) and is hopeless at N = 1000.

Takeaway: the parity of one triangle wall decides between three and four colors.

## Why It Works

1. Edge rule: a player links to the nearest player to its right in each of the rows y-1, y and y+1. Each player adds at most three right edges.
2. Straight edges never cross, so the graph is planar and four colors suffice (Four Color Theorem).
3. One color fits exactly when there are no edges. Two colors fit exactly when there is no triangle, because every cycle in this graph contains a triangle.
4. All bounded faces are triangles. For such a plane graph, three colors fit exactly when every inner vertex has even degree (Heawood; Diks, Kowalik and Kurowski).
5. An inner vertex is one whose surrounding faces are all triangles. Its d triangles form a d-cycle in the dual graph, and an odd d-cycle blocks the two-coloring of the dual that a three-coloring would give.
6. Angular order around a player: below-row neighbors left to right, below-right, same-row right, above-right, above-row neighbors right to left, same-row left.

The main terms:

| Term | Meaning |
|---|---|
| nextRight | first player at or right of a column in a row |
| adjacency | sorted neighbor lists |
| angularOrder | neighbors around one player in rotation order |
| hasCycle | union-find found a closed walk |

A script trace for one six-player case:

```
players sorted by x: (1,2) (2,1) (3,2) (4,1) (5,3) (6,2)
edges: 1-2 1-3 1-5 2-3 2-4 3-4 3-5 3-6 4-6 5-6
player 3 at (3, 2) has neighbors [1, 2, 4, 5, 6] and degree 5
neighbors in angular order: 2 4 6 5 1
consecutive pairs: 2-4 4-6 6-5 5-1 1-2
all pairs are edges: True
degree is odd -> 4 colors
```

Player 3 sits inside five triangles, an odd wall, so this case needs four colors.

## Code

**Scanner.** Reads one token as an integer.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner skips spaces, tabs and CRLF, and reads digits until a separator.

**Nearest right table.** For every row and column, store the first player at or right of that column.

```nim
  var nextRight = newSeq[seq[int]](maxRow + 2)
  for row in 0..<nextRight.len:
    nextRight[row] = newSeq[int](maxColumn + 2)
  for player in 0..<playerCount:
    nextRight[playerRow[player]][playerColumn[player]] = player + 1
  for row in 0..<nextRight.len:
    var nearest = 0
    for column in countdown(maxColumn + 1, 0):
      if nextRight[row][column] != 0:
        nearest = nextRight[row][column]
      nextRight[row][column] = nearest
```

One backward scan per row fills the table, so each edge lookup is O(1). A stored value is a player index plus one, so zero means no player.

**Edges and cycle.** Each player links to its nearest right neighbor in three rows, and union-find flags the first cycle.

```nim
  for player in 0..<playerCount:
    let column = playerColumn[player]
    let row = playerRow[player]
    for neighbourRow in [row - 1, row, row + 1]:
      if neighbourRow < 0 or neighbourRow >= nextRight.len:
        continue
      let other = nextRight[neighbourRow][column + 1] - 1
      if other < 0:
        continue
      adjacency[player].add other
      adjacency[other].add player
      inc edgeCount
      let rootFirst = findRoot(parent, player)
      let rootSecond = findRoot(parent, other)
      if rootFirst == rootSecond:
        hasCycle = true
      else:
        parent[rootFirst] = rootSecond
```

A repeated root means a cycle, and every cycle here contains a triangle. The loop adds at most three edges per player.

**Angular order.** Neighbors split by row and side, then the two left groups are sorted by column.

```nim
        var belowLeft: seq[int] = @[]
        var belowRight: seq[int] = @[]
        var sameRight: seq[int] = @[]
        var aboveRight: seq[int] = @[]
        var aboveLeft: seq[int] = @[]
        var sameLeft: seq[int] = @[]
        for other in adjacency[vertex]:
          if playerRow[other] < row:
            if playerColumn[other] < column: belowLeft.add other
            else: belowRight.add other
          elif playerRow[other] > row:
            if playerColumn[other] < column: aboveLeft.add other
            else: aboveRight.add other
          else:
            if playerColumn[other] < column: sameLeft.add other
            else: sameRight.add other
        belowLeft = sorted(belowLeft, proc(first, second: int): int = byColumnAscending(playerColumn, first, second))
        aboveLeft = sorted(aboveLeft, proc(first, second: int): int = byColumnDescending(playerColumn, first, second))
        var angularOrder: seq[int] = @[]
        angularOrder.add belowLeft
        angularOrder.add belowRight
        angularOrder.add sameRight
        angularOrder.add aboveRight
        angularOrder.add aboveLeft
        angularOrder.add sameLeft
```

The rotation order is fixed: below left to right, below right, same right, above right, above right to left, same left.

**Triangle wall test.** Consecutive neighbors in rotation must be joined, and an odd degree then forces four colors.

```nim
        var surroundedByTriangles = true
        for position in 0..<angularOrder.len:
          let following = (position + 1) mod angularOrder.len
          if not hasEdge(adjacency, angularOrder[position], angularOrder[following]):
            surroundedByTriangles = false
            break
        if surroundedByTriangles:
          answer = 4
          break
```

The wrap pair closes the ring. Every pair joined means every face around the player is a triangle.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and parse | O(total input) | O(total input) |
| Edges | O(N) | O(N) |
| Sorting neighbors | O(N log N) | O(N) |
| Wall test | O(N log N) | O(N) |

| Measure | Big O |
|---|---|
| Time | O(N log N) per case |
| Space | O(N + maxRow * maxColumn) |

Brute-force coloring is exponential in N, which is why the parity criterion matters.
