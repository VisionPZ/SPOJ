# INVESORT — Inversion Sort (SPOJ)

https://www.spoj.com/problems/INVESORT/

## Problem

Ten albums sit in a row, each marked with a different letter from `a` to `j`. One move picks a contiguous block and flips its order. Given the current row and the wanted row, report the fewest flips that reach the wanted row.

Input is one line per test case with two strings `C` and `D`, each a permutation of `abcdefghij`. The final line is `* *` and ends the file. Output is one integer per test case: the minimum number of flips.

| Item | Value |
|---|---|
| Albums per case | exactly 10, letters `a`..`j` |
| Test cases | as many as the file holds, until `* *` |
| Answer range | 0 to 9 |
| Time limit | 89.26 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Sample:

```
abcdefghij adcbefghij
abcdefghij abcdefghij
bcdaefghji beagfcdhji
* *
```

Output:

```
1
0
2
```

## Idea

A flip never changes which albums exist, only their order, so rename the wanted row as `0,1,...,9` and the task becomes "how many flips sort this permutation?". Think of a subway map: one search from the central station gives the distance to every station, and each later question is a lookup. The program runs one breadth-first search over all `10! = 3,628,800` orderings, where an edge is one flip. It stores every distance in a flat byte array indexed by Lehmer rank, so each query costs one rank computation and one array read. A per-query search would repeat the same exploration on every line and can time out on a large file.

## Why It Works

1. Relabeling is free. `D` gives a map letter to position. Applied to `C` it yields a permutation `P`. A flip of a block in the rows is the same flip in `P`, so the answer depends only on `P`.
2. A flip is its own inverse. So the distance from `P` to the sorted row equals the distance from the sorted row to `P`, and one search from the sorted row covers every query.
3. Breadth-first search on an unweighted graph reaches a state first at its shortest distance. The flip graph is unweighted, so the recorded distance is exact.
4. Lehmer rank is a bijection from orderings to `0..3628799`, so a byte array of that size holds every distance.

| Term | Meaning |
|---|---|
| `smaller[i]` | elements right of slot `i` with a smaller value |
| `rank` | `smaller[0]*9! + smaller[1]*8! + ... + smaller[9]*0!` |
| `delta` | sum over flipped slots of `(new[i] - old[i]) * (9-i)!` |
| `nextRank` | `rank + delta` |

5. Reversing slots `l..r` changes only Lehmer digits `l..r`. Digit `i` counts elements smaller than `P[i]` to its right. The right side splits into the untouched suffix and the reversed middle, and two bit masks plus a popcount lookup give that count in constant time.

Worked example:

| Current | Wanted | Mapped row | Answer |
|---|---|---|---|
| `abcdefghij` | `adcbefghij` | `0 3 2 1 4 5 6 7 8 9` | 1 |
| `abcdefghij` | `abcdefghij` | `0 1 2 3 4 5 6 7 8 9` | 0 |
| `bcdaefghji` | `beagfcdhji` | `0 5 6 2 1 4 3 7 8 9` | 2 |

For the first row, `D` fixes `a` to 0, `d` to 1, `c` to 2 and `b` to 3, so `C` maps to `0 3 2 1 4 5 6 7 8 9`. Flipping slots 1..3 turns `3 2 1` into `1 2 3`, which sorts the row in one move. Every answer is a distance already in the table.

## Code

Reading the whole stream once, then scanning tokens by hand:

```
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos
```

One bulk read and one buffer write keep IO off the measured path.

Lehmer rank of an ordering, the index into the distance array:

```
proc rankOf(permutation: array[albumCount, int]): int =
  result = 0
  for leftIndex in 0..<albumCount:
    var smaller = 0
    for rightIndex in leftIndex + 1..<albumCount:
      if permutation[rightIndex] < permutation[leftIndex]:
        inc smaller
    result += smaller * factorial[albumCount - 1 - leftIndex]
```

The inner count is at most 9 comparisons, so a query rank costs under 50 steps.

The rank update for one flip of slots `leftIndex..rightIndex`:

```
      for slot in countdown(rightIndex, leftIndex):
        let element = currentPermutation[leftIndex + rightIndex - slot]
        let smallerCount = int(popcountTable[(rightMask or runningMask) and ((1 shl element) - 1)])
        delta += (smallerCount - lehmerDigits[slot]) * weight[slot]
        runningMask = runningMask or (1 shl element)
      let nextRank = currentRank + delta
      if distanceTable[nextRank] == 255:
        distanceTable[nextRank] = currentDistance + 1
        visitQueue[tailIndex] = int32(nextRank)
        inc tailIndex
```

`rightMask` holds the untouched suffix and `runningMask` the reversed middle. A 1024-entry popcount table turns the smaller-element count into one lookup.

Answering a line, mapping `C` through `D` and reading the table:

```
  var albumPosition: array[albumCount, int]
  for index in 0..<albumCount:
    albumPosition[int(desiredOrder[index]) - 97] = index
  var permutation: array[albumCount, int]
  for index in 0..<albumCount:
    permutation[index] = albumPosition[int(currentOrder[index]) - 97]
  outputBuffer.add $distanceTable[rankOf(permutation)]
  outputBuffer.add '\n'
```

## Complexity

| Phase | Cost |
|---|---|
| Table build | `10!` states, 45 flips each, O(10) rank update per flip |
| One query | O(10^2) to rank the row, O(1) to read the answer |
| Memory | 3.6 MB of distance bytes plus 14.5 MB queue |

Total time is O(10! · 45 · 10) for the shared table and O(10^2) per line. Space is O(10!). Searching separately for each line would repeat the whole exploration and grow with the case count.
