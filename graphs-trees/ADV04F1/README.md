# ADV04F1 — Four Chips (Hard) (SPOJ)

<https://www.spoj.com/problems/ADV04F1/>

## Problem

Four indistinguishable chips start on cells 1, 2, 3 and 4 of a 70-cell line. One move slides a chip to a neighbouring cell, or reflects it across another chip. For each target set of four cells, print the fewest moves needed to reach it.

Input starts with the number of cases T, then T lines, each holding four cells a1 < a2 < a3 < a4. Output is one integer per line: the minimum move count for that target.

| Item | Bound |
|---|---|
| Board cells | n = 70, fixed |
| Test cases | 1 ≤ T ≤ 10000 |
| Chip cells | 1 ≤ a1 < a2 < a3 < a4 ≤ 70 |
| Judge limit | 3.289 s, 1536 MB, 50000 B source |

The sample input:

```
2
1 2 3 4
1 3 4 6
```

The sample output:

```
0
1
```

## Idea

Walk every possible chip placement once, then answer each query with a single lookup. It is like crossing every name off a list once instead of re-reading the list for every question.

The program runs a breadth-first search over all placements of four chips on the 70 cells. There are C(70,4) = 916895 legal placements, and the search visits each one once from the fixed start. It records the move count in `distanceTable`, so a query costs one array read.

A fresh search per query is the naive way, and it repeats the same walk up to 10000 times. One shared walk removes that repetition entirely.

## Why It Works

1. Chips are indistinguishable, so a placement is a sorted quadruple of cells.
2. Sorting after every move keeps exactly one representative per placement.
3. Every move has an inverse: a slide reverses, and a mirror across the same chip reverses. The placement graph is therefore undirected.
4. On an undirected graph, breadth-first search gives shortest distances, and the first label a placement receives is final.
5. The board size is fixed at 70, so one table serves every query.

The quantities involved:

| Quantity | Expression |
|---|---|
| Encoded index | p0 + 70·p1 + 70²·p2 + 70³·p3 |
| Answer for a target | stored distance minus one |

Worked example. Start (1, 2, 3, 4), target (1, 3, 4, 6). Reflect the chip on cell 2 across the chip on cell 4: 2·4 − 2 = 6. The chips become (1, 3, 4, 6), so the answer is 1.

## Code

Encoding a placement as one integer, so the table is a flat array:

```
proc encodeState(sortedCells: array[chipCount, int]): int =
  result = sortedCells[0] + sortedCells[1] * secondBase +
           sortedCells[2] * thirdBase + sortedCells[3] * fourthBase
```

Seeding the search from the fixed start, with 1 marking "visited at distance 0":

```
  let startState = encodeState([0, 1, 2, 3])
  distanceTable[startState] = 1
  stateQueue[0] = int32(startState)
  var head = 0
  var tail = 1
  while head < tail:
```

Pulling the four chip cells back out of the encoded index:

```
    var remaining = currentState
    var cellOfChip: array[chipCount, int]
    for chipIndex in 0 ..< chipCount:
      cellOfChip[chipIndex] = remaining mod boardCells
      remaining = remaining div boardCells
```

The mirror move, which is the only non-local jump and the reason the graph is not a simple path:

```
        let mirrorCell = 2 * cellOfChip[mirrorIndex] - ownCell
```

The hand integer scanner, which walks the whole input buffer by index and allocates nothing:

```
proc nextInteger(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Answering one query by decoding, encoding and looking up the stored distance:

```
  for _ in 0 ..< caseCount:
    var queryCells: array[chipCount, int]
    for chipIndex in 0 ..< chipCount:
      queryCells[chipIndex] = nextInteger(inputData, scanPos) - firstBase
    let queryState = encodeState(queryCells)
    outputBuffer.add $(int(distanceTable[queryState]) - 1)
    outputBuffer.add '\n'
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Build the table | O(916895 · 20) moves | O(70⁴) bytes |
| Each query | O(1) | O(1) |
| Total | O(70⁴ + T) | O(70⁴) |

Big O for n = 70: O(n⁴ + T) time and O(n⁴) space. A per-query search would cost O(T · n⁴), which is why the shared table wins when T is large.
