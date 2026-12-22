# SBACT — Slow Growing Bacteria (SPOJ)

<https://www.spoj.com/problems/SBACT/>

## Problem

A bacteria colony lives on an n×n grid. Each second, every cell gains one bacterium when the cell itself or one of its four neighbors already holds at least k bacteria. Cells never lose bacteria. Given the starting grid, find the first second when the total population reaches m, or report that it never will.

The input starts with the number of test cases t. Each case gives n, k and m, then n rows of n integers: the initial population of every cell. The output is one line per case: the number of seconds, or `Not possible`.

| Item | Bound |
|---|---|
| Grid side n | 2 to 100 |
| Growth threshold k | 1 to 245 |
| Target population m | 1 to 245 |
| Cells with population ≥ k | at most n |
| Test cases t | not stated |
| Cell values | integers, no stated bound |
| Judge limit | 509 ms (the page prints 0.509s–1s; the minimum is used), 1536 MB, 50000 B source |

Values are read as 64-bit integers and m is never trusted to be small, because the statement bounds t, k and the cell values loosely or not at all.

The sample input:

```
1
3 5 15
0 0 0
0 3 0
0 0 5
```

The sample output:

```
3
```

Three seconds pass before the colony grows from 8 to at least 15 bacteria.

## Idea

Picture ink spreading on paper: a cell starts to grow one second after ink (a population of at least k) first touches it or one of its neighbors, and it never stops. If a cell starts growing at second a, then at second s it has contributed exactly max(0, s − a) new bacteria. So the whole answer depends on one number per cell: its **activation moment**.

How long a cell takes to become hot is a shortest path. A cell with v < k bacteria needs k − v seconds of growth after a hot neighbor appears, so entering that cell costs w = k − v seconds; a cell already at k costs 0. The moment a cell is hot is therefore the cheapest path from any initially hot cell, with those node costs. That is a multi-source Dijkstra on the grid. Because the costs are small integers, a Dial bucket queue does it in linear time; a binary heap covers the rare case of enormous k.

The activation moment of a cell is the smallest hot moment in its closed neighborhood, and Dijkstra settles cells in nondecreasing hot order, so the activation moments arrive already sorted. They are stored as run-length events. Between two consecutive moments the running total is a straight line, initial + count·s − prefix, so the crossing of m is solved with one division per event instead of simulating every second. This makes the running time independent of m: the test with m = 10¹⁸ costs exactly as much as m = 245.

## Why It Works

1. A hot cell stays hot, because populations never decrease.
2. A non-hot cell with value v grows only after a neighbor is hot, needs k − v growths, and grows once per second, so its hot moment is w + the smallest neighbor hot moment.
3. That recurrence is a shortest-path relaxation with node weight w, so Dijkstra gives every hot moment exactly.
4. A cell grows from the moment any cell of its closed neighborhood is hot, so its activation moment is the minimum of those hot moments.
5. Dijkstra pops cells in nondecreasing hot moment, so each activation moment is the smallest still unassigned and the event list is sorted.
6. For s between two moments, total(s) = initial + Σ over assigned cells of (s − a) = initial + count·s − prefix, a line.
7. The smallest s on that line with total ≥ m is ceil((m − initial + prefix) / count); if it lies before the next moment it is the answer, otherwise the next event repeats the step.
8. If a cell is hot, the total grows without bound, so an answer always exists; if no cell is hot, nothing can ever grow.

Terms in the algorithm:

| Term | Meaning |
|---|---|
| `weight` | seconds of growth a cell needs to become hot, max(0, k − v) |
| `distance` | hot moment found by Dijkstra |
| `assigned` | cell's activation moment is already known |
| `eventDistance`, `eventCount` | run-length sorted activation moments |
| `prefixSum`, `count` | sum and number of moments consumed so far |

A script trace of the sample:

```
hot times: source(8)=0, cells 5 and 7 = 0, center = 5
activation moments (sorted): 0 0 0 5 5 5 5 ...
initial=8 m=15
event 0 (x3): candidate=ceil((15-8+0)/3)=3
event 5:      candidate 3 <= 5 -> answer 3
```

The three cells around the source grow every second, so the total passes 15 at second 3.

## Code

**Integer scanner.** One pass over the whole input buffer, with a sentinel byte so the inner loop needs no bounds check.

```nim
var inputData = readAll(stdin)
inputData.add '\0'
var scanPos = 0

proc nextInt64(): int64 =
  let data = inputData
  var pos = scanPos
  while uint8(data[pos]) - 48'u8 > 9'u8 and data[pos] != '-':
    inc pos
  var negative = false
  if data[pos] == '-':
    negative = true
    inc pos
  var value: int64 = 0
  while uint8(data[pos]) - 48'u8 <= 9'u8:
    value = value * 10 + int64(int(data[pos]) - 48)
    inc pos
  scanPos = pos
  if negative: -value else: value
```

The unsigned digit test `uint8(c) - 48'u8 <= 9'u8` is one subtraction and one comparison per byte.

**Recording a moment.** Activation moments append to the event list in sorted order; equal moments merge into one event.

```nim
proc assignCell(cell: int, moment: int64) =
  if not assigned[cell]:
    assigned[cell] = true
    inc momentCount
    momentSum += moment
    if eventLen > 0 and eventDistance[eventLen - 1] == moment:
      inc eventCount[eventLen - 1]
    else:
      eventDistance[eventLen] = moment
      eventCount[eventLen] = 1
      inc eventLen
```

**Solving the line.** One division per event; the loop stops as soon as the candidate falls before the next moment.

```nim
  for event in 0 ..< eventLen:
    let moment = eventDistance[event]
    if count > 0 and candidate <= moment:
      answer = candidate
      solved = true
      break
    count += int64(eventCount[event])
    prefixSum += int64(eventCount[event]) * moment
    let needed = target - initialTotal + prefixSum
    candidate = needed div count
    if candidate * count < needed:
      inc candidate
```

**Early exit.** Once the line at the current settled distance already reaches m, every later moment is irrelevant and Dijkstra stops.

```nim
      assignNeighborhood(node, side, currentDistance)
      if answerCandidate(target, initialTotal) <= currentDistance:
        break
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Dijkstra per case | O(n² + D), D = largest settled distance | O(n²) |
| Answer walk | O(number of events) ≤ O(n²) | O(n²) |
| Output | O(t) | O(t) |

With the bucket queue D is at most the grid diameter times the largest weight, so for the stated k ≤ 245 it is a small multiple of n²; the heap path is O(n² log n). Nothing depends on m.

| Measure | Big O |
|---|---|
| Time | O(input bytes + t·n²) |
| Space | O(input bytes + n²) |

The naive form simulates every second until the total reaches m, which is O(m·n²) per case and dies when m or k is large.
