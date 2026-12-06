# KNIGHTS — Knights of the Round Table (SPOJ)

<https://www.spoj.com/problems/KNIGHTS/>

## Problem

Some knights hate each other. A legal seating is a cycle of an odd number of knights in which no two neighbors hate each other. Count the knights that belong to no such cycle and must be expelled.

Input holds several cases. Each starts with `n` and `m`, then `m` hate pairs using one-based numbers; `0 0` ends the input. Output has one expelled count per case.

| item | bound |
|---|---|
| knights `n` | 1 to 1000 |
| hate pairs `m` | 1 to 1000000 |
| judge limit | 2000 ms, 1536 MB |

The sample is reproduced below.

```
5 5
1 4
1 5
2 5
3 4
4 5
0 0
```

```
2
```

## Idea

Turn hate pairs into friendship edges. A legal table is then an odd cycle in the friendship graph. A knight can sit exactly when it lies in a non-bipartite biconnected component, because a graph component holds an odd cycle precisely when two-coloring fails.

The program builds the complement graph, splits it with Tarjan's biconnected-component algorithm, and two-colors each component. Every vertex in an odd component is marked as able to sit. Checking every possible cycle for every knight would be exponential; one component pass settles all of them.

The takeaway: odd cycle membership is a local property of one biconnected component.

## Why It Works

1. Two neighbors at the table must be friends, so a seating is a cycle in the friendship graph.
2. An odd cycle exists in a connected graph exactly when the graph is not two-colorable.
3. Biconnected components split the graph at articulation points, where no cycle can pass through two blocks at once.
4. Every vertex of a non-two-colorable block lies on an odd cycle inside that block.
5. A vertex in a two-colorable block, or in no block at all, cannot sit.
6. Marking the vertices of odd blocks and counting the rest gives the expelled knights.

| term | meaning |
|---|---|
| `adjacency` | friendship graph, the complement of the hate pairs |
| `edgeStack` | edges waiting to form one biconnected component |
| `componentMark` | marks vertices that belong to the current component |
| `colorValue` | two-coloring used to detect an odd cycle |
| `canSit` | marks knights that lie in an odd component |

The sample friendship graph has three blocks: triangle `1 2 3`, edge `2 4`, and edge `3 5`. Only the triangle is odd, so knights 4 and 5 are expelled.

## Code

**Input and state.** The scanner reads every case from one buffered string.

```nim
var hates: array[maxKnights * maxKnights, bool]
var adjacencyRow: array[maxKnights * maxKnights, int16]
var degree: array[maxKnights, int32]
var discovery: array[maxKnights, int32]
var lowLink: array[maxKnights, int32]
var parentVertex: array[maxKnights, int32]
var colorValue: array[maxKnights, int32]
var componentMark: array[maxKnights, int32]
var inComponent: array[maxKnights, int32]
var canSit: array[maxKnights, bool]
var edgeStack: array[maxKnights * maxKnights, int32]
var edgeStackSize = 0
var componentVertices: array[maxKnights, int32]
var vertexQueue: array[maxKnights, int32]
var discoveryTimer = 0'i32
var componentId = 0'i32
var componentSerial = 0'i32
```

`edgeStack` holds the edges of the component being built.

`componentSerial` lets the pop loop collect each vertex once without clearing an array.

**Odd-cycle test.** A breadth-first two-coloring marks a component as odd when an edge joins equal colors.

```nim
proc examineComponent(setSize: int) =
  componentId += 1
  for memberIndex in 0 .. setSize - 1:
    componentMark[int(componentVertices[memberIndex])] = componentId
  var queueHead = 0
  var queueTail = 0
  let startVertex = componentVertices[0]
  colorValue[int(startVertex)] = 0
  vertexQueue[queueTail] = startVertex
  queueTail += 1
  var oddCycle = false
  while queueHead < queueTail and not oddCycle:
    let currentVertex = int(vertexQueue[queueHead])
    queueHead += 1
    let rowBase = currentVertex * maxKnights
    for neighborIndex in 0 .. int(degree[currentVertex]) - 1:
      let neighbor = int(adjacencyRow[rowBase + neighborIndex])
      if componentMark[neighbor] != componentId:
        continue
      if colorValue[neighbor] == -1:
        colorValue[neighbor] = 1 - colorValue[currentVertex]
        vertexQueue[queueTail] = int32(neighbor)
        queueTail += 1
      elif colorValue[neighbor] == colorValue[currentVertex]:
        oddCycle = true
        break
  if oddCycle:
    for memberIndex in 0 .. setSize - 1:
      canSit[int(componentVertices[memberIndex])] = true
  for memberIndex in 0 .. setSize - 1:
    colorValue[int(componentVertices[memberIndex])] = -1
```

The component mark keeps the coloring inside one block.

Colors are reset only for the vertices of the finished block.

**Component discovery.** Tarjan's low-link pass pops one block after each completed subtree.

```nim
proc visitVertex(startVertex: int) =
  discovery[startVertex] = discoveryTimer
  lowLink[startVertex] = discoveryTimer
  discoveryTimer += 1
  let rowBase = startVertex * maxKnights
  for neighborIndex in 0 .. int(degree[startVertex]) - 1:
    let neighbor = int(adjacencyRow[rowBase + neighborIndex])
    if discovery[neighbor] == -1:
      parentVertex[neighbor] = int32(startVertex)
      edgeStack[edgeStackSize] = int32(startVertex)
      edgeStack[edgeStackSize + 1] = int32(neighbor)
      edgeStackSize += 2
      visitVertex(neighbor)
      if lowLink[neighbor] < lowLink[startVertex]:
        lowLink[startVertex] = lowLink[neighbor]
      if lowLink[neighbor] >= discovery[startVertex]:
        var setSize = 0
        componentSerial += 1
        while true:
          edgeStackSize -= 2
          let savedFirst = int(edgeStack[edgeStackSize])
          let savedSecond = int(edgeStack[edgeStackSize + 1])
          if inComponent[savedFirst] != componentSerial:
            inComponent[savedFirst] = componentSerial
            componentVertices[setSize] = int32(savedFirst)
            setSize += 1
          if inComponent[savedSecond] != componentSerial:
            inComponent[savedSecond] = componentSerial
            componentVertices[setSize] = int32(savedSecond)
            setSize += 1
          if savedFirst == startVertex and savedSecond == neighbor:
            break
        examineComponent(setSize)
    elif neighbor != int(parentVertex[startVertex]) and discovery[neighbor] < discovery[startVertex]:
      edgeStack[edgeStackSize] = int32(startVertex)
      edgeStack[edgeStackSize + 1] = int32(neighbor)
      edgeStackSize += 2
      if discovery[neighbor] < lowLink[startVertex]:
        lowLink[startVertex] = discovery[neighbor]
```

Only distinct vertices enter `componentVertices`, so its size is at most `n`.

The pop stops at the tree edge that opened the block.

**Complement construction.** A pair becomes a friendship edge only when it is not in the hate matrix.

```nim
  for knightIndex in 0 .. requestedKnights - 1:
    degree[knightIndex] = 0
  for firstKnight in 0 .. requestedKnights - 1:
    for secondKnight in firstKnight + 1 .. requestedKnights - 1:
      if not hates[firstKnight * requestedKnights + secondKnight]:
        adjacencyRow[firstKnight * maxKnights + int(degree[firstKnight])] = int16(secondKnight)
        degree[firstKnight] += 1
        adjacencyRow[secondKnight * maxKnights + int(degree[secondKnight])] = int16(firstKnight)
        degree[secondKnight] += 1
```

Each adjacency row reserves room for every possible neighbor, so dense cases do not repeatedly reallocate.

The hate matrix is filled before this pass and indexed by both directions.

## Complexity

One pass over all pairs builds the complement; Tarjan then scans its edges.

| phase | time | space |
|---|---|---|
| read hate pairs | `O(m)` | one boolean matrix |
| complement | `O(n^2)` | adjacency lists |
| Tarjan and coloring | `O(n^2 + m)` | discovery, low, color arrays |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | `O(n^2 + m)` per case |
| space | `O(n^2)` for the hate matrix and adjacency |

Trying every cycle for every knight would be exponential in `n`, so the component pass is necessary.
