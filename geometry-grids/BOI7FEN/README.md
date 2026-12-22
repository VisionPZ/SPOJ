# BOI7FEN — Fence (SPOJ)

<https://www.spoj.com/problems/BOI7FEN/>

## Problem

Given up to 100 axis-parallel forbidden rectangles, find the shortest axis-parallel closed fence. The fence must enclose the first rectangle and avoid the interior of every rectangle.

Input starts with the building count m, then m lines `tx ty bx by`. The first rectangle holds the main mansion. Output is one integer: the minimum fence length.

| Item | Bound |
|---|---|
| Buildings | 1 to 100 |
| Coordinates | `0 <= tx < bx <= 10000`, `0 <= ty < by <= 10000` |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Every coordinate is at most 10000, so the geometry matters, not the number size.

Sample input:

```
4
8 4 13 8
2 1 6 7
4 7 9 11
14 7 19 11
```

Sample output:

```
32
```

## Idea

A fence is the border between an inside and an outside, so its length is a cut. Picture coloring a map: each small cell is either inside or outside, and the fence is the line where two colors meet.

The program compresses every rectangle side onto a coordinate line. Cells of one forbidden rectangle are merged, because a fence cannot cross a rectangle. Neighboring cells then get an edge weighted by their shared border. The shortest fence is the cheapest cut between the mansion and the far ring, found with Dinic's max-flow.

Trying every polygon shape instead is exponential in the number of rectangles.

## Why It Works

1. A shortest fence bends only on lines through rectangle sides. A segment between two such lines can slide to one of them without entering a rectangle or growing.
2. The sorted lines split the plane into cells. Any fence follows cell borders, so it colors cells inside or outside.
3. The main mansion must be inside, and the ring beyond every building must be outside.
4. A fence cannot cross a rectangle interior. A rectangle is connected, so all its cells share one color.
5. Merging a rectangle's cells into one node enforces fact 4. Two rectangles that only share a border stay separate, since a fence may run along that border.
6. Each border between two cells has capacity equal to its geometric length. A cut therefore costs exactly the fence length.
7. A cut may hold extra loops or holes. Deleting them leaves a valid fence and cannot increase length. The minimum cut is the shortest fence.

| Term | Meaning |
|---|---|
| `cell` | small rectangle between consecutive x and y lines |
| `component` | cells joined because one forbidden rectangle covers them |
| `cut` | cell borders separating inside cells from outside cells |
| `capacity` | length of one shared border |
| `outer ring` | cells beyond all buildings, always outside |

The table names every quantity used by the model.

A script trace on three inputs:

```
sample
  buildings: 4
  rectangles: (8, 4, 13, 8) (2, 1, 6, 7) (4, 7, 9, 11) (14, 7, 19, 11)
  compressed x lines: 10   y lines: 7   cells: 54
  shortest fence: 32
wide box
  buildings: 3
  rectangles: (0, 0, 5, 1) (0, 0, 1, 4) (4, 0, 5, 4)
  compressed x lines: 6   y lines: 5   cells: 20
  shortest fence: 18
blocked box
  buildings: 3
  rectangles: (0, 0, 5, 1) (0, 0, 1, 10) (3, 4, 7, 6)
  compressed x lines: 7   y lines: 7   cells: 36
  shortest fence: 30
```

The first case is the sample, and the third shows another building forcing a detour.

## Code

**Read all input.** One pass fills a buffer, then a digit scanner returns each integer.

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

The scanner skips spaces, tabs, carriage returns and blank lines. It reads each byte once.

**Compress coordinates.** Sorting and removing duplicates turns up to 200 sides into lines.

```nim
proc sortUnique(values: var seq[int]) =
  sort(values, compareInts)
  var writeIndex = 1
  for readIndex in 1..<values.len:
    if values[readIndex] != values[writeIndex - 1]:
      values[writeIndex] = values[readIndex]
      inc writeIndex
  values.setLen(writeIndex)
```

The write index never passes the read index, so the update is in place.

**Merge each rectangle.** Every cell inside one forbidden rectangle joins one component.

```nim
  for column in leftColumn..<rightColumn:
    for row in topRow..<bottomRow:
      unite(baseCell, row * columnCount + column)
```

The union is transitive, so overlapping rectangles merge automatically.

**Weight the borders.** Adjacent cells with different components get an edge of the shared length.

```nim
    if column + 1 < columnCount:
      let neighborComponent = componentOfCell[cell + 1]
      if component != neighborComponent:
        let edgeLength = yCoordinates[row + 1] - yCoordinates[row]
        addArcPair(component, neighborComponent, edgeLength, edgeLength)
```

A horizontal step shares a vertical border, so its length is a height difference. Both directions get the same capacity, because the fence has no direction.

**Build levels.** A breadth-first pass labels each node by distance from the source.

```nim
proc buildLevels(): bool =
  for node in 0..<nodeCount:
    level[node] = -1
  level[sourceNode] = 0
  var queueHead = 0
  var queueTail = 0
  queue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let node = queue[queueHead]
    inc queueHead
    var arc = head[node]
    while arc != -1:
      let target = arcTarget[arc]
      if arcCapacity[arc] > 0 and level[target] < 0:
        level[target] = level[node] + 1
        queue[queueTail] = target
        inc queueTail
      arc = arcNext[arc]
  level[sinkNode] >= 0
```

The boolean result tells the main loop whether another phase is possible.

**Augment a path.** The bottleneck is pushed along the current path, then the search retreats to the first saturated arc.

```nim
      var bottleneck = high(int)
      for depth in 0..<pathLength:
        if arcCapacity[pathArcs[depth]] < bottleneck:
          bottleneck = arcCapacity[pathArcs[depth]]
      for depth in 0..<pathLength:
        arcCapacity[pathArcs[depth]] -= bottleneck
        arcCapacity[pathArcs[depth] xor 1] += bottleneck
```

Residual capacity returns on the paired arc through `xor 1`, so later phases can undo flow.

**Print the cut.** The fence length is the total flow.

```nim
var answer = 0
while buildLevels():
  answer += sendBlockingFlow()

var outputBuffer = ""
outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
```

One write flushes the single answer line.

## Complexity

Let V be the number of merged components plus two, and E the number of cell borders.

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Compress | O(m log m) | O(m) |
| Merge | O(m * cells) | O(cells) |
| Max flow | O(V^2 E) worst case | O(V + E) |
| Output | O(1) | O(1) |

The grid holds at most 201 x 201 cells, so V is at most about 40 000.

| Measure | Big O |
|---|---|
| Time | O(V^2 E) worst case, a few phases in practice |
| Space | O(V + E) |

A polygon search over rectangle arrangements is exponential, which is why the cut model wins.
