# KDOMINO — K-dominant array (SPOJ)

<https://www.spoj.com/problems/KDOMINO/>

## Problem

A subarray of length `L` is `k`-dominant when some value occurs at least `ceil(L/k)` times. For each query range and factor, answer `YES` or `NO` in input order.

Input starts with `N` and `Q`, then the array of `N` values, then `Q` lines of `l`, `r`, and `k`. Output has one answer per query.

| item | bound |
|---|---|
| elements `N` | 1 to 200000 |
| queries `Q` | 1 to 200000 |
| values | positive 32-bit integers |
| sum of `k` | at most 500000 |
| judge limit | 2000 ms, 1536 MB |

The sample is reproduced below.

```
8 3
1 4 2 3 2 2 5 3
2 6 2
1 8 2
1 8 3
```

```
YES
NO
YES
```

## Idea

Sweep the queries in an order that keeps both window edges nearby, like a waiter serving tables in one pass instead of crossing the room for every order. This is Mo's algorithm. Each edge move adds or removes one value, and a live frequency table answers the query immediately.

The program compresses large values into small ids, sorts queries by left block with alternating right direction, and moves one window through all of them. A `countOfCounts` array keeps the largest frequency current, so no scan of the frequency table is needed. Recomputing a range from scratch for every query would cost `O(NQ)`, which is far too slow.

The takeaway: one moving window turns a pile of independent range scans into one sweep.

## Why It Works

1. A range of length `L` is dominant exactly when some value occurs at least `ceil(L / k)` times.
2. That required count is `requiredCount`; a required count of one is always true.
3. Mo's order keeps left endpoints in blocks and sweeps right endpoints in alternating directions.
4. Adding or removing one array element changes one frequency by one.
5. `countOfCounts` records how many values have each frequency, so the maximum frequency rises in O(1) and falls only when its bucket empties.
6. The answer is `YES` when `maxFrequency` reaches `requiredCount`, and `NO` otherwise.

| term | meaning |
|---|---|
| `requiredCount` | `ceil(spanLength / k)` |
| `occurrenceCounts` | frequency of each compressed value in the live window |
| `countOfCounts` | how many values currently have each frequency |
| `maxFrequency` | largest frequency in the live window |
| `blockSize` | left-endpoint block width used for sorting |

For the sample, query `2 6 2` spans five values and needs three occurrences; value 2 has three, so the answer is `YES`. Query `1 8 2` needs four and the best value has three, so `NO`. Query `1 8 3` needs three and value 2 has three, so `YES`.

## Code

**Compression and queries.** Values are sorted once, then each array slot is mapped to a small id.

```nim
type QueryRecord = object
  leftPos: int
  rightPos: int
  requiredCount: int
  answerIndex: int

proc compareNumbers(leftValue: int, rightValue: int): int =
  leftValue - rightValue

proc findValueId(sortedValues: seq[int], target: int): int =
  var lowIndex = 0
  var highIndex = sortedValues.len - 1
  while lowIndex <= highIndex:
    let middleIndex = (lowIndex + highIndex) div 2
    if sortedValues[middleIndex] < target:
      lowIndex = middleIndex + 1
    elif sortedValues[middleIndex] > target:
      highIndex = middleIndex - 1
    else:
      return middleIndex
  return lowIndex
```

`answerIndex` restores input order after sorting.

The binary search maps a raw value to its compressed id.

**Sort order.** Left blocks are ordered, and the right edge alternates direction.

```nim
proc compareQueries(leftQuery: QueryRecord, rightQuery: QueryRecord): int =
  let leftBlock = leftQuery.leftPos div blockSize
  let rightBlock = rightQuery.leftPos div blockSize
  if leftBlock != rightBlock:
    return leftBlock - rightBlock
  if (leftBlock and 1) == 1:
    return rightQuery.rightPos - leftQuery.rightPos
  return leftQuery.rightPos - rightQuery.rightPos
```

Alternating direction avoids a full right-edge reset between blocks.

The comparator is a strict ordering, so the sort is deterministic.

**Window updates.** One add changes one frequency and one bucket count.

```nim
proc addOccurrence(valueId: int) =
  let oldCount = occurrenceCounts[valueId]
  if oldCount > 0:
    countOfCounts[oldCount] -= 1
  let newCount = oldCount + 1
  occurrenceCounts[valueId] = newCount
  countOfCounts[newCount] += 1
  if newCount > maxFrequency:
    maxFrequency = newCount

proc removeOccurrence(valueId: int) =
  let oldCount = occurrenceCounts[valueId]
  countOfCounts[oldCount] -= 1
  let newCount = oldCount - 1
  occurrenceCounts[valueId] = newCount
  countOfCounts[newCount] += 1
  if oldCount == maxFrequency and countOfCounts[oldCount] == 0:
    maxFrequency -= 1
```

A frequency bucket is decremented before the value moves.

The maximum falls only when the old top bucket becomes empty.

**Sweep.** The four edge loops move the window to each sorted query.

```nim
for query in queryRecords:
  while currentRight < query.rightPos:
    currentRight += 1
    addOccurrence(compressedValues[currentRight])
  while currentLeft > query.leftPos:
    currentLeft -= 1
    addOccurrence(compressedValues[currentLeft])
  while currentRight > query.rightPos:
    removeOccurrence(compressedValues[currentRight])
    currentRight -= 1
  while currentLeft < query.leftPos:
    removeOccurrence(compressedValues[currentLeft])
    currentLeft += 1
  if query.requiredCount <= 1 or maxFrequency >= query.requiredCount:
    answers[query.answerIndex] = "YES\n"
  else:
    answers[query.answerIndex] = "NO\n"
```

The order of the four loops keeps the window valid at every step.

An empty window is never queried, because `l <= r`.

## Complexity

The sweep dominates.

| phase | time | space |
|---|---|---|
| sort values | `O(N log N)` | one sorted array |
| compress | `O(N log N)` | one id array |
| sort queries | `O(Q log Q)` | one query array |
| sweep | `O((N + Q) sqrt N)` | frequency arrays |
| output | one line per query | one answer array |

| measure | Big O |
|---|---|
| time | `O((N + Q) sqrt N + N log N + Q log Q)` |
| space | `O(N + Q)` |

Recomputing every range would cost `O(NQ)`, which is about 4 * 10^10 steps at the maximum.
