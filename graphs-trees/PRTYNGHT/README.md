# PRTYNGHT — Party Night (SPOJ)

https://www.spoj.com/problems/PRTYNGHT/

## Problem

Each villager attends one round-one party and one round-two after-party, and no two villagers attend the exact same pair of events.
Given the list of villager pairs who met at least once, decide whether a valid event schedule can produce those exact meetings.

Input holds several test cases separated by blank lines and ends with a line containing `0`.
Each case starts with `n` villagers and `m` meeting pairs, followed by `m` lines of distinct indices `i j`.
Output `YES` for each consistent case and `NO` otherwise.

This table lists the statement constraints and judge limits.

| Item | Value |
| --- | --- |
| Villagers `n` | `1 <= n <= 100` |
| Meeting pairs `m` | `0 <= m <= 1000` |
| Endpoint indices `i, j` | `0 <= i, j < n`, `i != j`, no duplicates |
| Time limit | 100 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

All numbers are non-negative integers, so the scanner skips non-digits and stops when `n` reads `0`.

Sample input:

```
4 4
0 1
0 2
1 2
2 3

4 5
0 1
0 2
1 2
2 3
0 3

7 11
0 1
0 2
0 4
1 3
1 5
1 6
2 4
2 5
3 5
3 6
5 6

0
```

Sample output:

```
YES
NO
YES
```

## Idea

Think of each villager as a schedule card with two stamps: one pub from round one and one pub from round two.
The meeting graph is the line graph (edge-intersection graph) of a simple bipartite graph.
Its left side holds round-one pubs and its right side holds round-two pubs.

Every meeting edge pulls together all common neighbors of its two endpoints into one party clique.
We partition all edges into cliques, ensure each villager joins at most two cliques, and 2-color the clique links with breadth-first search (BFS).
Trying every pair of round assignments by backtracking explodes exponentially, while bitset clique partitioning finishes in a fraction of a millisecond.

That turns a schedule search into a direct partition and 2-coloring check.

## Why It Works

1. If a valid schedule exists, two villagers share a unique party whenever they meet.
   No third villager can meet both through opposite rounds, because that would create a triangle in a bipartite graph.
2. For any edge `(startNode, endNode)`, the set `{startNode, endNode} union (N(startNode) intersect N(endNode))` equals the full party clique containing that edge.
3. Check every pair inside that candidate set for an unassigned edge.
   Any missing or already-used edge breaks the unique-clique rule (an induced diamond or overlap) and returns `NO`.
4. Each villager attends one round-one party and one round-two after-party, so `cliqueCountOfVertex` cannot exceed `2`.
5. Link two cliques whenever a villager belongs to both of them.
   A valid 2-coloring (`1` and `2`) splits cliques into round-one pubs and round-two pubs with no odd cycle conflict.
6. Villagers in zero cliques receive two private pubs, and villagers in one clique receive one private pub on the opposite round.
7. Two `uint64` words store all `100` villager bits without heap allocation, split cleanly at `WordSplit = 64`.

This table summarizes the terms used in the solver.

| Term | Meaning |
| --- | --- |
| `adjLo`, `adjHi` | Two-word adjacency bitset for each villager |
| `unassignedLo`, `unassignedHi` | Bitset of meeting edges not yet placed in a clique |
| `cliqueTotal` | Number of discovered party cliques of size at least two |
| `cliqueCountOfVertex` | Count of cliques containing each villager (`0`, `1`, or `2`) |
| `cliqueAdjLo`, `cliqueAdjHi` | Adjacency bitset between cliques sharing a villager |

Two cliques can never share two villagers because every edge is cleared from `unassigned` once.

This table traces the third sample (`n = 7`, `m = 11`) through the clique partition.

| Clique | Members | Edges cleared | Round color |
| --- | --- | --- | --- |
| `K0` | `{0, 1}` | 1 | 1 |
| `K1` | `{0, 2, 4}` | 3 | 2 |
| `K2` | `{1, 3, 5, 6}` | 6 | 2 |
| `K3` | `{2, 5}` | 1 | 1 |

All `1+3+6+1=11` edges partition cleanly.
Shared villagers `0`, `1`, `2`, `5` form the even 4-cycle `K0-K1-K3-K2-K0`, yielding `YES`.

## Code

Find the lowest set bit index in a nonzero 64-bit word:

```nim
proc ctz64(mask: uint64): int {.inline.} =
  let isolated = mask xor (mask - 1'u64)
  DeBruijnIdx[int((isolated * DeBruijnMul) shr 58)]
```

`isolated` sets bits up through the lowest `1` bit, and the multiply-shift maps that mask into `DeBruijnIdx` in `O(1)` time.

Build each party clique from common neighbors, verify every internal edge is unassigned, clear those edges, and connect shared cliques:

```nim
    var cliqueLo = adjLo[startNode] and adjLo[endNode]
    var cliqueHi = adjHi[startNode] and adjHi[endNode]
    setBit(cliqueLo, cliqueHi, startNode)
    setBit(cliqueLo, cliqueHi, endNode)
    var memberCount = 0
    var lowWord = cliqueLo
    while lowWord != 0'u64:
      cliqueMembers[memberCount] = ctz64(lowWord)
      inc memberCount
      lowWord = lowWord and (lowWord - 1'u64)
    var highWord = cliqueHi
    while highWord != 0'u64:
      cliqueMembers[memberCount] = ctz64(highWord) + WordSplit
      inc memberCount
      highWord = highWord and (highWord - 1'u64)
    for memberIdx in 0..<memberCount:
      let memberNode = cliqueMembers[memberIdx]
      var needLo = cliqueLo
      var needHi = cliqueHi
      if memberNode < WordSplit:
        needLo = needLo and not (1'u64 shl memberNode)
      else:
        needHi = needHi and not (1'u64 shl (memberNode - WordSplit))
      if (unassignedLo[memberNode] and needLo) != needLo or
         (unassignedHi[memberNode] and needHi) != needHi:
        return false
      unassignedLo[memberNode] = unassignedLo[memberNode] and not needLo
      unassignedHi[memberNode] = unassignedHi[memberNode] and not needHi
      let usedCount = cliqueCountOfVertex[memberNode]
      if usedCount >= 2:
        return false
      if usedCount == 1:
        addCliqueEdge(firstCliqueOfVertex[memberNode], cliqueTotal)
        cliqueCountOfVertex[memberNode] = 2
      else:
        firstCliqueOfVertex[memberNode] = cliqueTotal
        cliqueCountOfVertex[memberNode] = 1
    inc cliqueTotal
```

Checking `unassigned` against `needLo` and `needHi` verifies completeness and edge uniqueness in two bitwise comparisons per member.
Clearing only `memberNode`'s row preserves the reverse bits until the loop visits each partner, and `usedCount >= 2` rejects claws and triples.

Check bipartiteness of the clique-intersection graph with iterative BFS:

```nim
proc isCliqueGraphBipartite(cliqueTotal: int): bool =
  for idx in 0..<cliqueTotal:
    cliqueColor[idx] = 0
  for rootClique in 0..<cliqueTotal:
    if cliqueColor[rootClique] != 0:
      continue
    cliqueColor[rootClique] = 1
    var head = 0
    var tail = 1
    bfsQueue[0] = rootClique
    while head < tail:
      let currentClique = bfsQueue[head]
      inc head
      let nextColor = int8(3 - int(cliqueColor[currentClique]))
      var lowWord = cliqueAdjLo[currentClique]
      while lowWord != 0'u64:
        let neighborClique = ctz64(lowWord)
        lowWord = lowWord and (lowWord - 1'u64)
        if cliqueColor[neighborClique] == 0:
          cliqueColor[neighborClique] = nextColor
          bfsQueue[tail] = neighborClique
          inc tail
        elif cliqueColor[neighborClique] != nextColor:
          return false
      var highWord = cliqueAdjHi[currentClique]
      while highWord != 0'u64:
        let neighborClique = ctz64(highWord) + WordSplit
        highWord = highWord and (highWord - 1'u64)
        if cliqueColor[neighborClique] == 0:
          cliqueColor[neighborClique] = nextColor
          bfsQueue[tail] = neighborClique
          inc tail
        elif cliqueColor[neighborClique] != nextColor:
          return false
  return true
```

Each clique is visited once and colored `1` or `2` using `3 - currentColor`, avoiding recursion stack usage.
A mismatch detects any odd cycle of cliques and returns `false` immediately.

## Complexity

Let `n` be the villager count, `m` the meeting edge count, and `k <= n` the clique count.

This table breaks down time and extra space per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Reset and load adjacency bitsets | `O(n + m)` | `O(n + m)` |
| Clique extraction and edge clearing | `O(n + m)` | `O(n)` |
| Clique-graph BFS 2-coloring | `O(n)` | `O(n)` |
| Buffered input and output per case | `O(m)` | `O(ReadChunkBytes + FlushBlockBytes)` |

Every villager joins at most two cliques, so clique sizes sum to at most `2n`.
Total work per case is `O(n + m)` using `O(n + m)` fixed static memory.
A naive schedule search tests exponential party assignments, while bitset clique partitioning runs linear in input size.
