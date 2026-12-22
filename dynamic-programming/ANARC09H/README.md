# ANARC09H — Land Division (SPOJ)

<https://www.spoj.com/problems/ANARC09H/>

## Problem

A kingdom is N city points on a rectangular map. K sons each take one region of a grid made by K-1 straight lines. All lines run the same way, either all vertical or all horizontal, and no line may cross a city. A region's unfairness is the gap between its city count and the fair share N/K. The task is the smallest average unfairness over the K regions.

Input: each case gives `N K` on one line, then N lines with a city `x y`. The file ends with the line `0 0`.
Output: for case k, the line `k. A/B`, where `A/B` is the minimum average as an irreducible fraction and `B = 1` for a whole number.

| Item | Bound |
|---|---|
| Cities per case | N ≤ 100 000 |
| Sons per case | K ≤ 10, and K ≤ N |
| Coordinates | 0 ≤ x, y ≤ 100 000, integers, duplicates allowed |
| Cases | one or more, until `0 0` |
| Time limit | 1.328 s |
| Memory limit | 1536 MB |
| Source limit | 50000 bytes |

The K ≤ 10 bound keeps the DP narrow, and N ≤ 100 000 forces a near-linear algorithm.

The sample case:

```
6 3
0 4
1 3
2 3
3 1
4 4
5 0
4 3
0 0
1 1
1 1
0 0
0 0
```

```
1. 0/1
2. 8/9
```

## Idea

All lines run the same way, so a division is a cut of the cities into K consecutive piles after sorting by one coordinate. Picture slicing a long row of coins into K piles without breaking a stack.

The program sorts the cities by x, collapses equal coordinates into group sizes, and runs a DP over the number of sons on prefix sums. A pile with t cities costs `f(t) = |K*t - N|`. Because `f` is convex, the best previous cut for position p never lies left of the best cut for p-1. Divide-and-conquer optimization uses that and fills each DP layer in O(m log m) for m groups. The same routine runs on the y coordinates, and the smaller cost wins.

A plain DP tries every previous cut for every position, which is O(K m²) and about 10¹¹ steps at the limits. The Monge property removes that scan.

Takeaway: sort, group, and run one convex DP per axis.

## Why It Works

1. A line never crosses a city, so cities sharing a coordinate always stay together. One group per distinct coordinate value is enough.
2. All lines share a direction, so after sorting, each region is a contiguous run of groups. Every division is K consecutive parts, and empty parts are legal because the map is any rectangle around the points.
3. The average is `(1/K) * Σ |c_i - N/K|`, which equals `(1/K²) * Σ |K*c_i - N|`. So it is enough to minimize the integer `S = Σ |K*c_i - N|` and reduce `S/K²`.
4. `f(t) = |K*t - N|` is convex. For p1 < p2 and q1 < q2 the matrix `M[p][q] = layer[q] + f(P[p] - P[q])` satisfies the Monge inequality. So the argmin over q never moves left as p grows.
5. Divide and conquer uses fact 4: solve the middle position, then search the left half only up to its best cut and the right half only from it. Each layer is O(m log m).

| Term | Meaning |
|---|---|
| `N` | cities in the case |
| `K` | sons, so also regions |
| baseline | `N/K`, the fair share |
| `c_i` | cities in region i |
| `S` | `Σ |K*c_i - N|` for the best division |
| answer | `S/K²`, reduced by the gcd |

A script-traced example for the second sample case, with group sizes `[2, 2]` and K = 3:

```
N=4 K=3 baseline=4/3
group sizes [2, 2] -> prefix sums [0, 2, 4]
1 son  cost |K*P- N|: [4, 2, 8]
2 sons min over cut: [8, 6, 4]
3 sons min over cut: [12, 10, 8]
best sum S=8 -> average 8/9
```

The last line is the sample answer 8/9: two groups of two cities, cut into three parts of sizes 0, 2 and 2.

## Code

**Bulk input and the hand scanner.** The whole stream is read once, then integers are parsed by index with no token objects.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value
```

The outer loop runs once per input byte, and `nextInt` runs once per number. Any whitespace, tab, CR or blank line separates numbers, so the parser needs no line structure.

**Collapse equal coordinates into group sizes.** After the sort, one pass counts each run of equal values.

```nim
proc collectGroupSizes(sortedCoordinates: seq[int]) =
  groupSizes.setLen 0
  var index = 0
  while index < sortedCoordinates.len:
    var endIndex = index
    while endIndex < sortedCoordinates.len and
        sortedCoordinates[endIndex] == sortedCoordinates[index]:
      inc endIndex
    groupSizes.add endIndex - index
    index = endIndex
```

Each index moves forward once, so the pass is O(N). The group sizes are the only city information the DP needs.

**One DP layer with divide and conquer.** For the middle position it scans only the allowed previous cuts, then recurses with narrowed cut ranges.

```nim
proc solveRange(lowPosition, highPosition, lowPrevious, highPrevious,
    partCount, cityCount: int) =
  if lowPosition > highPosition:
    return
  let middlePosition = (lowPosition + highPosition) div 2
  var bestPrevious = lowPrevious
  var bestCost = high(int)
  let lastPrevious = min(highPrevious, middlePosition)
  for previous in lowPrevious..lastPrevious:
    let partCities = prefixSum[middlePosition] - prefixSum[previous]
    let cost = currentLayer[previous] + abs(partCount * partCities - cityCount)
    if cost < bestCost:
      bestCost = cost
      bestPrevious = previous
  nextLayer[middlePosition] = bestCost
  solveRange(lowPosition, middlePosition - 1, lowPrevious, bestPrevious,
      partCount, cityCount)
  solveRange(middlePosition + 1, highPosition, bestPrevious, highPrevious,
      partCount, cityCount)
```

The total scan per recursion level is O(m), and the depth is log m. `min(highPrevious, middlePosition)` keeps the cut at or before the position, which is what allows empty parts.

**K-1 layers over two rolling rows.** The base layer is one region; each step adds one region.

```nim
proc minimumCost(partCount, cityCount: int): int =
  let groupTotal = groupSizes.len
  prefixSum.setLen(groupTotal + 1)
  prefixSum[0] = 0
  for index in 0..<groupTotal:
    prefixSum[index + 1] = prefixSum[index] + groupSizes[index]
  currentLayer.setLen(groupTotal + 1)
  for position in 0..groupTotal:
    currentLayer[position] = abs(partCount * prefixSum[position] - cityCount)
  nextLayer.setLen(groupTotal + 1)
  for parts in 2..partCount:
    solveRange(0, groupTotal, 0, groupTotal, partCount, cityCount)
    let savedLayer = currentLayer
    currentLayer = nextLayer
    nextLayer = savedLayer
  currentLayer[groupTotal]
```

Only two rows are alive at a time, so space stays O(m). The loop runs at most nine times because K ≤ 10.

**Write the reduced fraction.** The best of the two axes is reduced by the gcd and appended to the output buffer.

```nim
  let bestCost = min(horizontalCost, verticalCost)
  let denominator = sonCount * sonCount
  let divisor = greatestCommonDivisor(bestCost, denominator)
  outputBuffer.add $(caseIndex)
  outputBuffer.add ". "
  outputBuffer.add $(bestCost div divisor)
  outputBuffer.add '/'
  outputBuffer.add $(denominator div divisor)
  outputBuffer.add '\n'
  flushIfFull()
```

`S` is at most `2*K*N`, so it fits an int with no overflow. The buffer is flushed only when it passes 256 KiB, never per line.

## Complexity

One lead-in per phase, for m groups on one axis and c cases:

| Phase | Time | Space |
|---|---|---|
| Input read and scan | O(input bytes) | O(input bytes) |
| Sort both axes | O(N log N) | O(N) |
| Group sizes | O(N) | O(N) |
| DP per axis | O(K m log m) | O(m) |
| Output | O(c) | O(block) |

The DP dominates at the limits, and K ≤ 10 keeps it small.

| Measure | Big O |
|---|---|
| Time | O(N log N + K m log m) |
| Space | O(N) |

The naive DP would be O(K m²); the Monge property turns each layer into a divide-and-conquer search.
