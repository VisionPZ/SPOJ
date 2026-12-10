# PARTY2 — Party of Cloaked Killers (SPOJ)

<https://www.spoj.com/problems/PARTY2/>

## Problem

Killers are split into M nonempty groups on a circle. A killer in group x can see killers in group x mod M + 1. Given sightings "A sees B", find the largest and smallest M that fit every sighting, or print `-1 -1` when none fits.

Each block starts with N and E, then E lines of two killer numbers, A and B. Ten blocks run one after another with no leading count. Output has one line per block: largest M first, then smallest M, or `-1 -1` when the reports contradict each other. Here `-1 -1` is an exact output string defined by this contract.

The statement prints two concrete cases and abbreviates the remaining eight.

The bounds size the graph:

| item | bound |
|---|---|
| killers N | 1 to 100000 |
| sightings E | 1 to 180000 |
| groups M | 3 to N |
| test blocks | exactly 10 |
| judge limit | 500 ms, 1536 MB |

The edge count drives the scan, and the cycle lengths drive the answer.

Sample input:

```
6 5
1 2
2 3
3 4
4 1
3 5
3 3
1 2
2 1
2 3
```

Sample output:

```
4 4
-1 -1
```

## Idea

Numbering groups is like numbering seats around a circular table. Each sighting says the target sits one seat along, so walking around a closed chain must return to the same seat.

Give each killer an integer level, raised by 1 along a sighting and lowered by 1 against it. One walk over a connected piece fixes all its levels, leaving only one overall shift free. Each sighting then misses a perfect step by `level(B) - level(A) - 1`. A legal group count M divides every miss, so M divides their gcd `cycleGcd`.

When a cycle exists, `cycleGcd` is positive. The largest count is `cycleGcd`, and the smallest is the smallest divisor of `cycleGcd` that is at least 3. When no cycle exists, `cycleGcd` is zero. Each connected piece then uses a block of `max - min + 1` consecutive groups. The pieces can slide apart, so the largest count is the sum of those block sizes. A sum below 3 means no count is legal.

The scan costs O(N + E) per block. Checking every count separately would repeat the scan up to N times.

## Why It Works

1. A sighting A to B requires group(B) to be congruent to group(A) plus 1 modulo M.
2. A forward edge adds 1 to the level; a backward edge subtracts 1.
3. A walk over one connected piece assigns every level up to a single shift.
4. The miss of a sighting is unchanged when that shift moves.
5. Every legal M divides every miss, so M divides `cycleGcd`.
6. If M divides every miss, the levels modulo M satisfy every sighting.
7. A cycle of length L visits every residue modulo M when M divides L, so every group is nonempty.
8. With no cycle, piece i uses `span_i = max_i - min_i + 1` consecutive groups. Sliding the pieces apart gives `sum(span_i)` nonempty groups.
9. No larger count can fill its extra groups. If the sum is below 3, no legal count exists.

Terms and formulas:

| term | meaning |
|---|---|
| `levels` | integer step number assigned to each killer |
| `cycleGcd` | gcd of all sighting misses |
| `componentSpanSum` | sum of `max - min + 1` over the connected pieces |
| `minimumGroupCount` | lower bound 3 on the number of groups |
| `smallestGroups` | smallest divisor of `cycleGcd` that is at least 3 |

The gcd summarizes every cycle at once, without listing cycles.

The sample trace from gen.py:

```
levels [0, 1, 2, 3, 3, 0] shifts [0, 0, 0, -4, 0]
levels [0, 1, 2] shifts [0, -2, 0]
```

The first block has gcd 4, giving `4 4`. The second has gcd 2, which has no divisor of at least 3, giving `-1 -1`.

A forest trace from gen.py:

```
6 3
1 2
1 3
4 5
levels [0, 1, 1, 0, 1, 0] spans [2, 2, 1] sum 5
```

The three pieces use 2, 2 and 1 groups. Their sum is 5, so the answer is `5 3`.

## Code

**Input and graph storage.** The reader builds forward and backward edge lists for each block.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const minimumGroupCount = 3

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc gcdValues(leftValue, rightValue: int): int =
  var firstValue = leftValue
  var secondValue = rightValue
  while secondValue != 0:
    let remainder = firstValue mod secondValue
    firstValue = secondValue
    secondValue = remainder
  return firstValue

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One sentinel value marks the end of each adjacency chain.
Both directions use the same edge arrays, so memory stays linear in E.
The scanner reads all ten blocks without a block count.

**Level assignment.** A stack walk covers each weak component once, sets integer levels and measures its span.

```nim
while scanPos < inputData.len:
  let killerCount = nextInt(inputData, scanPos)
  let sightingCount = nextInt(inputData, scanPos)
  if killerCount <= 0 or sightingCount <= 0:
    break
  var outgoingHead = newSeq[int](killerCount)
  var incomingHead = newSeq[int](killerCount)
  var edgeSource = newSeq[int](sightingCount)
  var edgeTarget = newSeq[int](sightingCount)
  var nextOutgoing = newSeq[int](sightingCount)
  var nextIncoming = newSeq[int](sightingCount)
  for headIndex in 0 .. killerCount - 1:
    outgoingHead[headIndex] = -1
    incomingHead[headIndex] = -1
  for edgeIndex in 0 .. sightingCount - 1:
    let sourceKiller = nextInt(inputData, scanPos) - 1
    let targetKiller = nextInt(inputData, scanPos) - 1
    edgeSource[edgeIndex] = sourceKiller
    edgeTarget[edgeIndex] = targetKiller
    nextOutgoing[edgeIndex] = outgoingHead[sourceKiller]
    outgoingHead[sourceKiller] = edgeIndex
    nextIncoming[edgeIndex] = incomingHead[targetKiller]
    incomingHead[targetKiller] = edgeIndex
  var levels = newSeq[int](killerCount)
  var visited = newSeq[bool](killerCount)
  var traversalStack = newSeq[int](killerCount)
  var componentSpanSum = 0
  for startKiller in 0 .. killerCount - 1:
    if visited[startKiller]:
      continue
    levels[startKiller] = 0
    visited[startKiller] = true
    var lowestLevel = 0
    var highestLevel = 0
    var stackTop = 0
    traversalStack[stackTop] = startKiller
    stackTop += 1
    while stackTop > 0:
      stackTop -= 1
      let currentKiller = traversalStack[stackTop]
      var edgeIndex = outgoingHead[currentKiller]
      while edgeIndex != -1:
        let neighborKiller = edgeTarget[edgeIndex]
        if not visited[neighborKiller]:
          let assignedLevel = levels[currentKiller] + 1
          levels[neighborKiller] = assignedLevel
          if assignedLevel < lowestLevel:
            lowestLevel = assignedLevel
          if assignedLevel > highestLevel:
            highestLevel = assignedLevel
          visited[neighborKiller] = true
          traversalStack[stackTop] = neighborKiller
          stackTop += 1
        edgeIndex = nextOutgoing[edgeIndex]
      edgeIndex = incomingHead[currentKiller]
      while edgeIndex != -1:
        let neighborKiller = edgeSource[edgeIndex]
        if not visited[neighborKiller]:
          let assignedLevel = levels[currentKiller] - 1
          levels[neighborKiller] = assignedLevel
          if assignedLevel < lowestLevel:
            lowestLevel = assignedLevel
          if assignedLevel > highestLevel:
            highestLevel = assignedLevel
          visited[neighborKiller] = true
          traversalStack[stackTop] = neighborKiller
          stackTop += 1
        edgeIndex = nextIncoming[edgeIndex]
    componentSpanSum += highestLevel - lowestLevel + 1
```

Each killer enters the stack once, so the walk stays linear.
Following incoming edges lowers a level by one.
The span of a piece is its highest level minus its lowest level plus one.

**Gcd, span sum and verdict.** Every sighting contributes one miss, and the gcd or the span sum settles the answer.

```nim
  var cycleGcd = 0
  for edgeIndex in 0 .. sightingCount - 1:
    let shift = levels[edgeTarget[edgeIndex]] - levels[edgeSource[edgeIndex]] - 1
    if shift < 0:
      cycleGcd = gcdValues(cycleGcd, -shift)
    else:
      cycleGcd = gcdValues(cycleGcd, shift)
  if cycleGcd == 0:
    if componentSpanSum < minimumGroupCount:
      appendOutput("-1 -1")
    else:
      appendOutput($componentSpanSum & " " & $minimumGroupCount)
  elif cycleGcd < minimumGroupCount:
    appendOutput("-1 -1")
  else:
    var smallestGroups = cycleGcd
    for candidate in minimumGroupCount .. cycleGcd:
      if cycleGcd mod candidate == 0:
        smallestGroups = candidate
        break
    appendOutput($cycleGcd & " " & $smallestGroups)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The absolute shift keeps the gcd nonnegative.
A gcd below 3 rules out every legal group count.
With no cycle, the span sum sets the largest count.
The divisor scan stops at the first valid count of at least 3.

## Complexity

Graph storage, level assignment and the gcd pass each scale with edges.

| phase | time | space |
|---|---|---|
| input read | one pass over E sightings | one input string |
| graph build | one insert per sighting | six arrays sized N or E |
| level assignment | one visit per killer and edge | levels, visited and stack arrays |
| gcd and verdict | one gcd step per sighting | constant |

The stack visits each vertex once because `visited` blocks repeats.

| measure | Big O |
|---|---|
| time | O(N + E) per block |
| space | O(N + E) |

Testing each group count separately costs quadratic work, while one gcd pass settles all counts at once.
The fixed ten blocks keep total work proportional to total input size.
