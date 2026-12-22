# ANARC09J — National Treasure (SPOJ)

<https://www.spoj.com/problems/ANARC09J/>

## Problem

A museum hall is an R by C grid. Some cells hold guards. Every other cell holds an artefact. An artefact's type is a 12-bit number naming which of the 12 surrounding cells are its critical points. A staying artefact needs a guard on each of its critical points that lies inside the hall. Any artefact can instead be replaced by a hired guard, at a cost of one. Existing guards are free. Hire the fewest guards so every remaining artefact is secured.

Input is one or more cases, each starting with `R C` and then R rows of C integers. A value of `-1` marks an existing guard. Any other value is an artefact type below 4096. The list ends with the line `0 0`. For each case k print `k. G`, where G is the minimum number of hired guards.

| Item | Bound |
|---|---|
| Grid size | 1 ≤ R, C ≤ 50 |
| Cells per hall | at most 2500 |
| Artefact type | 0 ≤ T < 4096 |
| Critical points | at most 12 cells per artefact |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The 2500-cell grid bound drives the design.

The sample input:

```
1 3
512 -1 2048
2 3
512 2560 2048
512 2560 2048
0 0
```

The sample output:

```
1. 0
2. 2
```

## Idea

The aha moment: this is a covering problem on a graph, not a search over guard placements. Think of each artefact as a wire that must end in a switch at one of its two ends: a guard on the artefact itself or a guard on the critical point.

Build a graph with one vertex per artefact cell. Add an edge between an artefact and each of its critical points that is also an artefact. A critical point that already holds a guard is already covered, so it needs no edge. Hiring a guard on a cell covers every edge that touches it. The cheapest set of guards is therefore a minimum vertex cover.

Color the grid like a chessboard by the parity of `row + col`. Every one of the 12 offsets changes that parity, so every edge joins an even cell to an odd cell and the graph is bipartite. König's theorem then says the smallest vertex cover equals the largest matching. The program computes that matching with Hopcroft-Karp, in `O(E sqrt V)` time for `E` edges and `V` vertices. Trying every subset of artefacts would cost `2^V`, which is hopeless at 2500 cells.

The takeaway: minimum guards is maximum bipartite matching.

## Why It Works

1. Each cell ends up either as a staying artefact or as a guard, since an artefact is only ever removed to place a guard.
2. A staying artefact forces a guard on every in-grid critical point.
3. So for each artefact and critical-point pair, at least one of the two cells must be a guard: that pair is an edge to cover.
4. A vertex cover of all edges secures every artefact that stays, because an unchosen artefact has all its neighbours chosen.
5. Every offset has an odd row-plus-column sum, so each edge joins cells of opposite parity. The graph is bipartite.
6. In a bipartite graph the largest matching has the same size as the smallest vertex cover, by König's theorem.
7. Guards that are already present cover their edges for free, so the program drops guard cells and their edges before matching.

The bit layout comes from the picture in the statement:

| Bit (zero-based) | Row offset | Col offset |
|---|---|---|
| 0 | -1 | -2 |
| 1 | -2 | -1 |
| 2 | -2 | 1 |
| 3 | -1 | 2 |
| 4 | 1 | 2 |
| 5 | 2 | 1 |
| 6 | 2 | -1 |
| 7 | 1 | -2 |
| 8 | -1 | 0 |
| 9 | 0 | 1 |
| 10 | 1 | 0 |
| 11 | 0 | -1 |

Every row has an odd offset sum, which is the parity fact the proof uses.

A script trace of the sample, where `512` is bit 9, `2048` is bit 11 and `2560` is both:

```
case 1: hall 1 x 3 with a guard in the middle
  (0,0) type 512  -> critical (0,1) guard
  (0,2) type 2048 -> critical (0,1) guard
  edges after dropping guards: none
  matching 0 -> answer 1. 0
case 2: hall 2 x 3, no guards
  (0,0)->(0,1)  (0,1)->(0,2)  (1,0)->(1,1)  (1,1)->(1,2)
  matching (0,0)-(0,1) and (1,0)-(1,1) -> size 2
  answer 2. 2
```

The second hall is two separate paths, so one guard per path covers all four edges.

## Code

**Input scanner.** It reads the whole stream once and walks it by index.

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
  while scanPos < inputData.len and inputData[scanPos] >= '0' and
      inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  sign * value
```

The minus branch is needed because `-1` marks a guard. Skipping separators handles spaces, tabs, CRLF and blank lines. Each byte is visited once.

**Edge building.** Only artefact-to-artefact pairs become edges.

```nim
      for bit in 0..11:
        if (artefact and (1 shl bit)) != 0:
          let targetRow = row + rowOffset[bit]
          let targetCol = col + colOffset[bit]
          if targetRow < 0 or targetCol < 0 or targetRow >= rows or targetCol >= cols:
            continue
          let target = targetRow * cols + targetCol
          if cellType[target] == -1:
            continue
          if parity == 0:
            adjacency[cell].add target
          else:
            adjacency[target].add cell
```

Off-grid critical points are secure and are skipped. A guard target is skipped because it is already covered. The edge is stored once, from the even cell to the odd cell. At most 12 edges leave each cell.

**Layered BFS.** It labels the even cells that the next DFS may follow.

```nim
proc bfs(leftCount: int): bool =
  var head = 0
  var tail = 0
  for index in 0..<leftCount:
    let cell = leftCells[index]
    if matchLeft[cell] == -1:
      level[cell] = 0
      queue[tail] = cell
      inc tail
    else:
      level[cell] = infinity
  var reachable = false
  while head < tail:
    let cell = queue[head]
    inc head
    for target in adjacency[cell]:
      let partner = matchRight[target]
      if partner == -1:
        reachable = true
      elif level[partner] == infinity:
        level[partner] = level[cell] + 1
        queue[tail] = partner
        inc tail
  reachable
```

The BFS starts from every unmatched even cell at level 0. A free odd cell means an augmenting path exists. Each cell enters the queue once, so one BFS costs `O(E)`.

**Augmenting DFS.** It walks only edges that go one level deeper.

```nim
proc dfs(cell: int): bool =
  for target in adjacency[cell]:
    let partner = matchRight[target]
    if partner == -1 or (level[partner] == level[cell] + 1 and dfs(partner)):
      matchLeft[cell] = target
      matchRight[target] = cell
      return true
  level[cell] = infinity
  false
```

A successful walk flips the matching along the path. Setting `level[cell]` to infinity prunes a dead cell for the rest of the phase. Recursion depth is bounded by the number of even cells, at most 1250.

**Matching loop.** One BFS phase feeds many DFS augmentations.

```nim
  while bfs(leftCount):
    for index in 0..<leftCount:
      let cell = leftCells[index]
      if matchLeft[cell] == -1 and dfs(cell):
        inc matching
```

Each phase increases the shortest augmenting path length, so there are `O(sqrt V)` phases. The final count is the minimum vertex cover size.

**Output.** One line per case, flushed in blocks.

```nim
  outputBuffer.add $caseIndex
  outputBuffer.add ". "
  outputBuffer.add $matching
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
```

The buffer is reused with `setLen 0`, so output costs one pass over the bytes.

## Complexity

Each phase of work is linear in the graph size except the matching itself.

| Phase | Time | Space |
|---|---|---|
| Read input | `O(input bytes)` | `O(input bytes)` |
| Build graph | `O(R * C * 12)` | `O(R * C * 12)` |
| Hopcroft-Karp | `O(E * sqrt(V))` | `O(V + E)` |
| Output | `O(cases)` | `O(block)` |

The per-hall graph has at most 2500 vertices and 30000 edges.

| Measure | Big O |
|---|---|
| Time per hall | `O(R * C * 12 + E * sqrt(V))` |
| Space | `O(R * C * 12)` |

Enumerating guard subsets instead would be `O(2^(R * C))`, which is why the matching reduction is the whole point.
