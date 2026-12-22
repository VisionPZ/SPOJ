# HISIX — Hi6 (SPOJ)

<https://www.spoj.com/problems/HISIX/>

## Problem

People form a social network. Each connection joins two people and carries a cost. The degree of separation between two people is the smallest total cost of a chain of connections between them. For each test case, report the largest separation over all pairs of people, or `INFINITE` when some person is cut off from another.

Input begins with the number of test cases. Each case begins with the number of connections N, then N lines, each holding two names and a cost D. Names are lowercase words. Output is one line per case: `Case #i: ` followed by the answer.

| Item | Bound |
|---|---|
| Test cases | 1 to 100 |
| Connections per case | 1 to 100000 |
| Name | 1 to 10 lowercase letters |
| Connection cost | 1 to 1000 |
| Judge limit | 1.447 s to 2.94 s, 1536 MB, 50000 B source |

The time limit is a range, so the harness uses its minimum, 1.447 s. The number of distinct people, not the connection count, drives the cost.

The sample case:

```
3
2
john judy 1
mary peter 1
3
john judy 7
john peter 2
judy peter 2
7
john judy 3
katie peter 4
john peter 2
judy mary 1
peter mary 2
john katie 1
katie mary 1
```

```
Case #1: INFINITE
Case #2: 4
Case #3: 3
```

## Idea

Six degrees of separation claims every pair of people is linked by a short chain. The aha moment here is that the network is a weighted graph, so a separation is a shortest path and the answer is the graph diameter, the largest shortest-path distance over all pairs. Think of each connection as a road with a toll: the separation between two people is the cheapest toll route, not the route with the fewest roads.

Two all-pairs methods are available and the program picks the cheaper one for each case. The first is Floyd-Warshall: a V by V table of cheapest separations, where V is the number of people, letting each person act as a middle point once. That costs O(V^3) time and O(V^2) space.

The second is Dijkstra from every person over a compressed adjacency list, with a binary heap keyed by distance: O(V (E log V)) time and O(V + E) space, where E is the number of connections. It resets its arrays with a generation stamp instead of clearing them per source, so a sparse case pays for its edges, not for V squared.

A cost estimate compares V^3 against V E log V and runs the smaller one. A small thick network keeps the dense table; a large thin one never allocates it. Trying every chain of connections instead is exponential in the number of people, so it dies on any real network.

The takeaway: weighted separations are shortest paths, and the widest separation is the diameter.

## Why It Works

1. A connection is an undirected edge with a positive cost, so a separation is a shortest-path distance.
2. After the middle loop has handled the first k people, `distance` holds the cheapest route between every pair whose internal people all come from that set.
3. Adding the next person as a middle point relaxes every pair through it, which covers every route whose internal people come from the larger set.
4. Positive costs mean no route improves by revisiting a person, so the table settles to the true shortest distances once every person has been a middle point.
5. The largest table entry is the maximum degree of separation, which is the answer.
6. Union-find groups people into connected components. More than one component means some pair has no route and the answer is `INFINITE`. One component means every pair is reachable and every table entry is finite.

The main terms:

| Term | Meaning |
|---|---|
| `componentParent` | union-find parent for each person |
| `infinityDistance` | 64-bit sentinel larger than any legal separation |
| `denseVertexLimit` | people count above which the dense table is never used |
| `preferDense` | cost estimate choosing between the two all-pairs methods |
| `distance` | cheapest known separation per pair or per source |
| `visitStamp` | generation marker that avoids clearing arrays per source |

The table names the quantities the proof talks about.

A script trace of the third sample case:

```
people: john judy katie mary peter
  john-judy 3 john-katie 1 john-mary 2 john-peter 2
  judy-katie 2 judy-mary 1 judy-peter 3
  katie-mary 1 katie-peter 3
  mary-peter 2
  
largest separation: 3 (peter to katie)
```

The entry judy-peter is 3 because the route through mary costs 1 + 2, while the direct connection is not cheaper. That matches the sample answer for case 3.

## Code

**Input scan.** Tokens are either a lowercase name or a digit run.

```nim
proc skipSeparators() =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(): int =
  skipSeparators()
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

proc nextName(): string =
  skipSeparators()
  result = ""
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    result.add inputData[scanPos]
    inc scanPos
```

The scanner is one pass over the whole buffer, so any run of spaces, tabs, carriage returns or blank lines separates tokens. A cost can touch the next name, as in the mangled sample text.

**Connectivity.** Union-find tracks which people belong to the same component.

```nim
proc findRoot(vertex: int): int =
  var root = vertex
  while componentParent[root] != root:
    root = componentParent[root]
  var current = vertex
  while componentParent[current] != root:
    let nextVertex = componentParent[current]
    componentParent[current] = root
    current = nextVertex
  root

proc joinComponents(firstVertex: int, secondVertex: int) =
  let firstRoot = findRoot(firstVertex)
  let secondRoot = findRoot(secondVertex)
  if firstRoot != secondRoot:
    componentParent[firstRoot] = secondRoot
```

Path compression keeps each lookup near constant. One pass over the edges fills the structure.

**Floyd-Warshall core.** Each middle person relaxes every source-target pair.

```nim
  for middle in 0..<vertexCount:
    let middleRow = middle * vertexCount
    for source in 0..<vertexCount:
      let sourceRow = source * vertexCount
      let distanceThroughMiddle = distance[sourceRow + middle]
      if distanceThroughMiddle < infinityDistance:
        for target in 0..<vertexCount:
          let candidate = distanceThroughMiddle + distance[middleRow + target]
          if candidate < distance[sourceRow + target]:
            distance[sourceRow + target] = candidate
```

The flat table keeps one row in cache while the middle row is scanned. The guard on `distanceThroughMiddle` skips unreachable sources, which matters while the graph is still disconnected.

**Heap Dijkstra.** Thin cases run one Dijkstra per person over a compressed adjacency list.

```nim
      let key = heapPop()
      let topVertex = int(key mod vertexKey)
      let topDistance = key div vertexKey
      if topDistance > distance[topVertex]:
        continue
      if topDistance > result:
        result = topDistance
      for slot in adjacencyStart[topVertex]..<adjacencyStart[topVertex + 1]:
        let neighbor = adjacencyTarget[slot]
        let candidate = topDistance + adjacencyCost[slot]
        if visitStamp[neighbor] != stamp or candidate < distance[neighbor]:
          visitStamp[neighbor] = stamp
          distance[neighbor] = candidate
          heapPush(candidate * vertexKey + int64(neighbor))
```

The heap packs distance and person into one 64-bit key, so each sift swaps one value. A stale entry is skipped by the `topDistance` check, and the `visitStamp` generation marker means no array is cleared between sources. Each edge is relaxed once per source.

**Dispatch and output.** Connectivity decides between `INFINITE` and a diameter, then a cost estimate picks the all-pairs method. Output is buffered.

```nim
  if componentCount > 1:
    appendOutput("INFINITE")
  else:
    var diameter: int64
    if preferDense(vertexCount, edgeCount):
      diameter = denseDiameter(vertexCount, edgeFrom, edgeTo, edgeCost)
    else:
      diameter = sparseDiameter(vertexCount, edgeFrom, edgeTo, edgeCost)
    appendOutput($diameter)
```

```nim
proc preferDense(vertexCount: int, edgeCount: int): bool =
  if vertexCount > denseVertexLimit:
    return false
  var logVertex = 1
  while (1 shl logVertex) < vertexCount:
    inc logVertex
  let denseWork = int64(vertexCount) * int64(vertexCount) * int64(vertexCount)
  let sparseWork = int64(vertexCount) * int64(edgeCount + 1) * int64(logVertex)
  denseWork <= sparseWork
```

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
```

The buffer flushes in blocks of `flushBlockBytes`, so a line is never written on its own.

## Complexity

Every phase is linear in the input except the all-pairs step.

| Phase | Time | Space |
|---|---|---|
| Read and map names | O(N) expected | O(V + N) |
| Connectivity | O(N α(V)) | O(V) |
| Dense all-pairs | O(V^3) | O(V^2) |
| Heap Dijkstra | O(V (E log V)) | O(V + E) |
| Output | O(T) | O(flush block) |

The table shows one all-pairs step per case, never both.

| Measure | Big O |
|---|---|
| Time | O(min(V^3, V (E log V))) per case |
| Space | O(V^2) dense or O(V + E) heap |

Enumerating every chain of connections is exponential, and running Dijkstra from every source is O(V (E log V)); the dense table wins when the network is small and thick.
