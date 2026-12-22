# CT25C — Roads in Berland (SPOJ)

<https://www.spoj.com/problems/CT25C/>

## Problem

A table gives the distance between every pair of cities in Berland, and new two-way roads open one at a time. After each opening, report the sum of shortest distances over all unordered city pairs.

The first line holds the city count n. The next n lines hold the n×n distance table. Then comes the road count k, followed by k lines `a b c`: a road between cities a and b with length c.

The output has k lines. Line i holds the total after the first i roads are open. Each unordered pair counts once.

| Item | Bound |
|---|---|
| Cities n | 2 ≤ n ≤ 300 |
| Planned roads k | 1 ≤ k ≤ 300 |
| Road length c | 1 ≤ c ≤ 1000 |
| Table entries | 0 on the diagonal, symmetric elsewhere |
| Largest total | below 2^63, so 64-bit integers |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The 300×300 table and the 300 roads drive the design.

Sample input:

```
3
0 4 5
4 0 9
5 9 0
2
2 3 8
1 2 1
```

Sample output:

```
17
12
```

## Idea

Picture a road atlas where one new highway opens at a time, and after each opening you must re-add every pairwise driving distance. The aha moment: a new road can only help paths that use it, so one two-sided pass over all pairs absorbs its whole effect.

First close the table with Floyd–Warshall, because a given entry may be longer than the true shortest route. Then, for a road of length c between a and b, update each pair by the formula d[i][j] = min(d[i][j], d[i][a] + c + d[b][j], d[i][b] + c + d[a][j]). That is O(n²) work per road instead of a full O(n³) recompute. Keep a running total and subtract each pair's drop as it happens.

The whole run costs O(n³ + k·n²), which is well inside the limit.

## Why It Works

1. The input table can overstate a distance, so the first Floyd–Warshall pass turns it into a true shortest-path table.
2. A shortest path either avoids the new road or uses it once. Using it twice would be a detour, and lengths are positive.
3. A path that uses the road once looks like i → a, then the road, then b → j, or the same with a and b swapped.
4. The two minimum terms cover both orientations, so one pass over all pairs finds every improvement.
5. Distances only shrink, so `totalSum += newValue - oldValue` per improved pair keeps the total exact.

| Term | Meaning |
|---|---|
| `distanceTable` | flat n×n table of current shortest distances |
| `cityCount` | number of cities n |
| `newRoadLength` | length c of the road that opens |
| `throughFrom` | best route i → a → b → j |
| `throughTo` | best route i → b → a → j |
| `totalSum` | sum over i < j, kept as int64 |

The trace below comes from a script that re-closes the sample table after each road.

```
start          d = [0,4,5]; [4,0,9]; [5,9,0]  sum = 18
road 2-3 = 8   d = [0,4,5]; [4,0,8]; [5,8,0]  sum = 17
road 1-2 = 1   d = [0,1,5]; [1,0,6]; [5,6,0]  sum = 12
```

The second road also shortens city2–city3 from 8 to 6, and the total drops by five, matching the sample's 12.

## Code

**Bulk input.** The whole stream lands in one string, so parsing touches memory once.

```nim
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

**Digit scanner.** It walks the buffer by index and allocates nothing per number.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

**Initial closure.** Floyd–Warshall over the given table costs O(n³) once.

```nim
for midCity in 0..<cityCount:
  let midRow = midCity * cityCount
  for fromCity in 0..<cityCount:
    let fromRow = fromCity * cityCount
    let viaMid = distanceTable[fromRow + midCity]
    for toCity in 0..<cityCount:
      let candidate = viaMid + distanceTable[midRow + toCity]
      if candidate < distanceTable[fromRow + toCity]:
        distanceTable[fromRow + toCity] = candidate
```

**Starting total.** Only i < j is summed, so each unordered pair counts once.

```nim
var totalSum: int64 = 0
for fromCity in 0..<cityCount:
  let fromRow = fromCity * cityCount
  for toCity in (fromCity + 1)..<cityCount:
    totalSum += distanceTable[fromRow + toCity]
```

**One road.** Both orientations are tried, and a symmetric write keeps the table consistent.

```nim
    for leftCity in 0..<cityCount:
      let leftRow = leftCity * cityCount
      for rightCity in (leftCity + 1)..<cityCount:
        let pairIndex = leftRow + rightCity
        let oldValue = distanceTable[pairIndex]
        var newValue = oldValue
        let throughFrom = distanceTable[leftRow + newRoadFrom] + newRoadLength + distanceTable[toRow + rightCity]
        if throughFrom < newValue:
          newValue = throughFrom
        let throughTo = distanceTable[leftRow + newRoadTo] + newRoadLength + distanceTable[fromRowEdge + rightCity]
        if throughTo < newValue:
          newValue = throughTo
        if newValue < oldValue:
          totalSum += newValue - oldValue
          distanceTable[pairIndex] = newValue
          distanceTable[rightCity * cityCount + leftCity] = newValue
```

**Output.** Answers accumulate in one buffer and flush in blocks.

```nim
  appendOutput($totalSum)
  outputBuffer.add '\n'
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(n² + k) | O(n² + k) |
| Initial closure | O(n³) | O(n²) |
| Starting total | O(n²) | O(1) |
| Each road | O(n²) | O(1) |
| k roads | O(k·n²) | O(1) |
| Output | O(k) | O(k) |

| Measure | Big O |
|---|---|
| Time | O(n³ + k·n²) |
| Space | O(n²) |

Recomputing all pairs after every road would cost O(k·n³), up to 300 times more work at the limits.
