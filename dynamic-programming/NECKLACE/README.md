# NECKLACE — Necklace (SPOJ)

<https://www.spoj.com/problems/NECKLACE/>

## Problem

For a given cycle of points, choose one radius per point so neighboring disks meet
and every other pair of disks stays apart. A solution exists for every test case.

Input: first `caseCount`, then `pointCount` and `pointCount` lines of two real coordinates.
Output: `pointCount` lines of real radii, each in `[0, 10000)`.
The checker allows a band of 0.00001 around each pairwise distance, so several answers are valid.

| Item | Bound |
|---|---|
| Test cases `caseCount` | 1 to 45 |
| Points per case | 2 to 100 |
| Coordinates | -1000 to 1000 |
| Radii | 0 to below 10000 |
| Checker band | 0.00001 on every pair sum |
| Judge limit | 1632 ms |

The statement's sample case and answer:

```
1
4
0 0
10 0
10 10
0 10
```

```
7
7
7
7
```

The answer above is one valid choice; the program prints the smallest feasible radii instead.

## Idea

Turn each "two radii add up to a distance" rule into a one-way inequality between two nodes.
Think of it as balancing a see-saw: each point gets a plus side and a minus side.

Make two nodes per point: a plus node holding the radius and a minus node holding its negative.
The radius is half the gap between the two node values.
Every pair rule becomes a bound on that gap, and all bounds together form shortest-path constraints.
Relaxing those constraints until stable gives valid node values in a few passes.
A naive search over radii has no useful bound; this sweep costs a few passes over the edge list.

Distances are scaled by 1,000,000 and kept as integers. Every printed radius has six decimals.

## Why It Works

Four facts prove the construction.

1. With plus value `p_i` and minus value `m_i`, the radius is `(p_i - m_i) / 2`.
2. For neighbors, `p_i - m_j >= d - e` and `p_j - m_i >= d - e` together give `r_i + r_j >= d - e`.
3. For other pairs, `m_j - p_i <= d + e` and `m_i - p_j <= d + e` give `r_i + r_j <= d + e`.
4. A shortest-path potential satisfies every bound at once, so both kinds of pair rule hold.

The constraint table:

| Rule | Edge | Weight |
|---|---|---|
| Neighbor lower bound | plus `i` to minus `j` | `-(d - e)` |
| Neighbor lower bound, mirrored | plus `j` to minus `i` | `-(d - e)` |
| Other-pair upper bound | minus `j` to plus `i` | `d + e` |
| Other-pair upper bound, mirrored | minus `i` to plus `j` | `d + e` |
| Radius nonnegative | plus `i` to minus `i` | 0 |
| Radius below ceiling | minus `i` to plus `i` | twice the ceiling |

A script-generated trace of the sample square:

```
scaled side 10000000 scaled diagonal 14142136
adjacent lower 9999996 nonadjacent upper 14142140
radii micro [4999998, 4999998, 4999998, 4999998]
formatted 4.999998 4.999998 4.999998 4.999998
adjacent sums 9999996 9999996 9999996 9999996
nonadjacent sums 9999996 9999996
```

Each adjacent sum reaches its lower bound. Each nonadjacent sum stays below its upper bound.

## Code

**Coordinate reader.** Handles signs and decimals from one input buffer.

```nim
proc nextCoordinate(inputData: string, scanPos: var int): float =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9') and
      inputData[scanPos] != '-' and inputData[scanPos] != '.':
    scanPos += 1
  var signValue = 1.0
  if scanPos < inputData.len and inputData[scanPos] == '-':
    signValue = -1.0
    scanPos += 1
  var wholePart = 0.0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    wholePart = wholePart * 10.0 + float(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  if scanPos < inputData.len and inputData[scanPos] == '.':
    scanPos += 1
    var fractionScale = 0.1
    while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
      wholePart += float(int(inputData[scanPos]) - firstDigitValue) * fractionScale
      fractionScale = fractionScale / 10.0
      scanPos += 1
  return signValue * wholePart
```

The scanner stops on a space or newline. Fractional digits are added with a shrinking scale.

**Fixed-point writer.** Six decimals with no floating-point printing.

```nim
proc appendMicro(microValue: int, outputBuffer: var string) =
  outputBuffer.add $(microValue div distanceScale)
  outputBuffer.add '.'
  var fractionValue = microValue mod distanceScale
  var fractionDigits: array[6, char]
  for digitIndex in countdown(5, 0):
    fractionDigits[digitIndex] = char(firstDigitValue + fractionValue mod 10)
    fractionValue = fractionValue div 10
  for digitIndex in 0 .. 5:
    outputBuffer.add fractionDigits[digitIndex]
```

Six digits give a step of 0.000001, far inside the checker band. All radii are nonnegative.

**Constraint edges.** Two nodes per point, plus a super-source at value zero.

```nim
  for pointIndex in 0 ..< pointCount:
    let nextIndex = (pointIndex + 1) mod pointCount
    let lowerBound = scaledDistance[pointIndex][nextIndex] - slackUnits
    edgeFrom.add pointIndex
    edgeTo.add pointCount + nextIndex
    edgeWeight.add -lowerBound
    edgeFrom.add nextIndex
    edgeTo.add pointCount + pointIndex
    edgeWeight.add -lowerBound
  for leftIndex in 0 ..< pointCount:
    for rightIndex in leftIndex + 2 ..< pointCount:
      if leftIndex == 0 and rightIndex == pointCount - 1:
        continue
      let upperBound = scaledDistance[leftIndex][rightIndex] + slackUnits
      edgeFrom.add pointCount + rightIndex
      edgeTo.add leftIndex
      edgeWeight.add upperBound
      edgeFrom.add pointCount + leftIndex
      edgeTo.add rightIndex
      edgeWeight.add upperBound
```

The closure pair `(0, pointCount-1)` is a neighbor, so the other-pair loop skips it.
Every rule is added in both directions, which is what makes the pair sum work.

**Relaxation.** Repeated edge passes settle all node values.

```nim
  var passIndex = 0
  while passIndex < nodeCount:
    var changed = false
    for edgeIndex in 0 ..< edgeFrom.len:
      let candidateDist = nodeDist[edgeFrom[edgeIndex]] + edgeWeight[edgeIndex]
      if candidateDist < nodeDist[edgeTo[edgeIndex]]:
        nodeDist[edgeTo[edgeIndex]] = candidateDist
        changed = true
    if not changed:
      break
    passIndex += 1
```

An unchanged pass proves every bound holds. A valid necklace guarantees no negative cycle.

**Emit.** Convert each node gap into a radius.

```nim
  for pointIndex in 0 ..< pointCount:
    let microRadius = (nodeDist[pointIndex] - nodeDist[pointCount + pointIndex]) div 2
    appendMicro(microRadius, outputBuffer)
    outputBuffer.add '\n'
```

The bound edges keep this gap nonnegative and below the ceiling. One buffer holds all output.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Scaled distances | O(N^2) pairs | N^2 integers |
| Edge build | O(N^2) pairs | O(N^2) edges |
| Relaxation | O(N^3) worst, few passes in practice | 2N node values |
| Output | one write per block | block buffer |

All arrays keep their capacity between cases.

| Measure | Big O |
|---|---|
| Time | O(N^2 + N * E) per case |
| Space | O(N^2) |

A direct search over radii has no polynomial bound; the shortest-path sweep settles every pair at once.
