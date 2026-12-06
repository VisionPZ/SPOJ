# HC10000 — Hofstadter–Conway 10000 dollar sequence (SPOJ)

<https://www.spoj.com/problems/HC10000/>

## Problem

For each of up to 10000 indices n, output the sum of the first n terms of the Hofstadter–Conway sequence, reduced modulo 10^9. The terms refer to earlier terms, so a direct loop cannot reach n = 10^18.

The input is one line with the number of cases, then one positive integer n per line. The output is one sum per line, in the same order.

| item | bound |
|---|---|
| tests T | 1 to 10000 |
| index n | 1 to 1000000000000000000 |
| modulus | 1000000000 |
| judge limit | 2 s (minimum of the 2 s–12 s range), 1536 MB |

The sequence starts a1 = a2 = 1 and an = a[a(n−1)] + a[n−a(n−1)] for n ≥ 3.

Sample input:

```
10
1
2
3
4
5
10
100
1000
1000000
1000000000
```

Sample output:

```
1
2
4
6
9
32
2818
269446
334706485
137951847
```

## Idea

The sequence is a family tree in disguise: give index i the parent a(i). The children of a node then occupy a block of consecutive indices, and a node's child count is the length of its value run. The same subtree shapes recur at every scale, so one stored subtree answers a cut that lands anywhere inside a twin of it.

A level is the block of indices from 2^(k−1)+1 to 2^k. Every index in a level shares one power-of-two offset. So a level needs two numbers only: its node count and the sum of its parent positions. A complete subtree of a given height and root degree is stored once, then a query walks a single path from the root. At each level the siblings left of the cut are stored subtrees. One child is entered. The siblings right of the cut add their roots only.

Summing a(i) term by term costs one step per index, which is 10^18 steps for the largest query. The walk pays a few hundred steps instead.

## Why It Works

1. a(2^k) = 2^(k−1), so level k runs from index 2^(k−1)+1 to 2^k and holds 2^(k−1) nodes.
2. Values in level k sit in (2^(k−2), 2^(k−1)] and never decrease, so each level is a list of equal-value runs.
3. Level k+1 comes from level k by replacing each run r with the runs 1, 2, …, r, then adding one to the final entry.
4. A node's children are consecutive indices. A node with r children has children with 1, 2, …, r children. The last child of a last-on-level node gets one more.
5. A subtree depends only on its height, its root degree and a last-on-level flag. One stored copy serves every query that cuts through it.
6. A node at depth d has value 2^(d−2) plus its parent's position in the level above. A count and a parent-position sum per level carry the whole subtree.
7. A prefix of a level is a few complete sibling subtrees plus one entered child, so the walk handles exactly one child per level.

| term | meaning |
|---|---|
| `countsTable` | exact node counts per level for each stored subtree |
| `sumsTable` | parent-position sums per level, reduced modulo 10^9 |
| `levelBase` | 2^(depth−2) modulo 10^9 for each depth |
| `offsetStack` | global start position of the current block at each depth |
| `walkPrefix` | one query, one path from the root down |

Counts stay exact so the cut test on `remaining` compares whole nodes, while parent sums stay reduced.

The script example uses n = 6. The terms begin 1, 1, 2, 2, 3, 4, so S(6) = 13. The walk starts at node 2. It takes the complete subtree of node 3 and adds node 4. It then enters node 4 and reaches node 6 with value 4.

The sample also gives S(10^9) = 259987670137951847, which leaves 137951847 after reduction.

## Code

**Depth offsets.** Each depth adds double the previous base, so values are recovered from a parent position alone.

```nim
const flushBlockBytes = 1 shl 17
const modulusValue = 1000000000'i64
const maximumLevel = 62
const tableStride = 68
const degreeLimit = 66
```

Three table sizes cover every reachable query: depth never passes 60, and a node degree never passes 62.
The base array is filled by one doubling pass.
The output buffer flushes at 128 KiB.

**Stored subtree.** Children are merged left to right, and the running count keeps each parent position correct.

```nim
        for childIndex in 1 .. degree:
          let lastChild = childIsLastChild(degree, childIndex, flagIndex == 1)
          let degreeOfChild = childDegreeOf(degree, childIndex, flagIndex == 1)
          let source = tableSlot(if lastChild: 1 else: 0, height - 1, degreeOfChild)
          var shift = 0'i64
          for level in 1 .. height:
            let addCount = countsTable[source + level]
            sumsTable[target + level + 1] = (sumsTable[target + level + 1] +
              sumsTable[source + level] +
              (addCount mod modulusValue) * (shift mod modulusValue)) mod modulusValue
            countsTable[target + level + 1] += addCount
            shift = running[level]
            running[level] += addCount
```

`shift` holds the number of nodes placed at the parent level before this child, so the shift excludes the new child.
Only the last child of a last-on-level node gains one degree.
Each stored shape costs one pass over its height.

**Complete subtree added to the answer.** One pass per level turns counts and parent sums into the answer.

```nim
proc placeAggregate(tableBase, tableLevel, levelTotal, depth: int) =
  var partial: int64 = 0
  for levelIndex in 1 .. levelTotal:
    let tableIndex = tableBase + tableLevel + levelIndex - 1
    let nodeCount = countsTable[tableIndex]
    partial = (partial +
      levelBase[depth + levelIndex] * (nodeCount mod modulusValue) +
      sumsTable[tableIndex] +
      (nodeCount mod modulusValue) * (offsetStack[depth][levelIndex - 1] mod modulusValue)) mod modulusValue
  answerSum = (answerSum + partial) mod modulusValue
```

`offsetStack[depth][levelIndex - 1]` is the number of nodes already placed at the parent level.
The three terms are the power-of-two part, the parent part and the global position shift.
Every product is reduced before it is multiplied, so int64 never overflows.

**One query.** Find the child that holds the cut, add the siblings before it, then enter it.

```nim
  if childIndex > 1:
    prefixSlot = tableSlot(0, height, childIndex - 1)
    placeAggregate(prefixSlot, 2, height, depth)
```

```nim
  walkPrefix(height - 1, cutDegree, cutLast, depth + 1,
             offsetStack[depth][0] + 1, remaining - consumed)
```

The prefix is the run of whole siblings left of the cut.
`remaining` counts the nodes still wanted at the deepest level, so only one child is entered per level.
The last line moves to that child and keeps the walk one level deep.

## Complexity

| phase | time | space |
|---|---|---|
| table build | one merge per height and degree pair | two int64 arrays |
| one query | one path of L levels, each L entries | none beyond the tables |
| output | one line per case | 128 KiB buffer |

The tables are built once and shared by all cases.

| measure | Big O |
|---|---|
| time | O(L^3 + T·L^2) |
| space | O(L^3) |

L = 60 for the largest index. Term-by-term summation would be O(n) per query, which is 10^18 steps.
