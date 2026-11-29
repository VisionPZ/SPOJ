# JRIDE — Jill Rides Again (SPOJ)

<https://www.spoj.com/problems/JRIDE/>

## Problem

For each bus route, find the stretch of consecutive roads whose niceness sum is largest.

Input: `b`, then for each route a stop count `s` and `s-1` road values. Output one line per route: the best start and end stops, or "no nice parts" if no sum is positive.

| Item | Bound |
|---|---|
| Routes `b` | several |
| Stops per route `s` | 2 to 100000 |
| Road value | absolute value at most 1000, never zero |
| Judge limit | 1000 ms, 1536 MB |

Long routes drive the design: one pass per road keeps the work linear.

The sample case:

```
3
3
-1
6
10
4
-5
4
-3
4
4
-4
4
-5
4
-2
-3
-4
```

```
The nicest part of route 1 is between stops 2 and 3
The nicest part of route 2 is between stops 3 and 9
Route 3 has no nice parts
```

## Idea

Keep a running sum and the smallest running sum seen so far. The difference is the best stretch ending here. This is like tracking your bank balance and remembering your lowest balance to find the best stretch of deposits.

The algorithm is Kadane's maximum-subarray method with prefix sums and a running minimum. Each road costs two comparisons and one addition. Testing every start and end pair costs O(s^2). That is far too slow for 100000 stops.

Track the index of the minimum too, because ties go to the longest stretch and then the earliest start. Takeaway: one sweep with a remembered low point settles every route.

## Why It Works

Two facts carry the proof.

1. The sum of roads from stop `a+1` to stop `b` equals `prefix[b] - prefix[a]`.
2. Maximizing that sum over all starts before `b` only needs the smallest prefix value; ties pick the farthest start, then the earliest.

| Term | Meaning |
|---|---|
| `prefixSum` | total niceness from stop 1 up to the current stop |
| `minPrefixValue` | smallest `prefixSum` seen so far |
| `minPrefixIndex` | stop where that smallest sum occurred |
| `candidateSum` | `prefixSum - minPrefixValue`, the best sum ending here |

The table shows that one minimum supplies both the best value and its start index.

A script-traced example from `gen.py` uses roads `[4, -5, 4, -3, 4, 4, -4, 4, -5]`:

```
end  prefix  minPrefix  best  start-end
4   4       0           4     1-4
5   -1      -1 (stop5)  4     1-4
6   3       -1           4     1-4
7   0       -1           4     1-4
8   4       -1           5     1-8
9   8       -1           9     1-10
10  4       -1           9     1-10
11  -1      -1           9     1-10
12  -6      -6 (stop12)  9     1-10
```

The best sum is 9, from stop 3 to stop 9. The output matches the sample's second route.

## Code

**Input reader.** Digits are scanned by index, with a sign branch for negative road values.

```nim
proc nextSignedInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ': pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value * signValue
```

`pos` survives across calls as a `var` parameter. No token object is created. The sign branch handles the negative niceness values the statement allows.

**Main sweep.** One pass over roads finds the best stretch and applies both tie rules.

```nim
  var prefixSum = 0
  var minPrefixValue = 0
  var minPrefixIndex = 0
  var bestSum = 0
  var bestStartIndex = 0
  var bestEndIndex = 0
  for stopOffset in 1 ..< stopCount:
    prefixSum += nextSignedInt(inputData, scanPos)
    let candidateSum = prefixSum - minPrefixValue
    let candidateLength = stopOffset - minPrefixIndex
    let bestLength = bestEndIndex - bestStartIndex
    if candidateSum > bestSum or
       (candidateSum == bestSum and candidateSum > 0 and
        (candidateLength > bestLength or
         (candidateLength == bestLength and minPrefixIndex < bestStartIndex))):
      bestSum = candidateSum
      bestStartIndex = minPrefixIndex
      bestEndIndex = stopOffset
    if prefixSum < minPrefixValue:
      minPrefixValue = prefixSum
      minPrefixIndex = stopOffset
```

The loop bound is `s-1` roads. The update happens before the minimum changes, so a candidate never uses a start after its own end. Updating the minimum only on strict decrease favours the earliest start on ties.

**Output.** One buffer holds every route line and flushes in 256 KiB blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`setLen 0` reuses the same allocation after each flush. The driver writes the tail once after all routes.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| One route | `s-1` additions and comparisons | constant |
| Output | one write per 256 KiB block | block buffer |

The table shows that work grows with the number of roads, not with the niceness values.

| Measure | Big O |
|---|---|
| Time | O(total roads) |
| Space | O(input size + block buffer) |

Checking every start and end pair costs O(s^2) per route. The sweep reaches the same answer in one linear pass.
