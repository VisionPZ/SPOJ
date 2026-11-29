# RPGAMES — Roll Playing Games (SPOJ)

<https://www.spoj.com/problems/RPGAMES/>

## Problem

Find the face values of the missing die so that chosen sums occur the requested number of ways.
The other dice are fixed, and every way of choosing faces counts separately.

Input: sets of dice, each starting with `n`, then `n` lines of faces, then a line with `r`, `m`,
and `m` pairs of wanted sum and wanted count. A line with a single 0 ends the input.
Output: the sorted `r` face values with the prefix "Final die face values are", or "Impossible".
Among solutions, pick the lexicographically smallest sorted list.

| Item | Bound |
|---|---|
| Known dice `n` | 1 to 20 |
| Faces per known die | 3 to 20 |
| Missing faces `r` | 1 to 6 |
| Wanted sums `m` | 1 to 10 |
| Face values | 1 to 50 |
| Wanted sums and counts | below 2^31 |
| Judge limit | 1918 ms |

The sample case and its answers:

```
1
4 1 10 15 20
5 5 2 3 3 1 11 3 16 4 26 1
1
6 1 2 3 4 5 6
6 3 7 6 2 1 13 1
4
6 1 2 3 4 5 6
4 1 2 2 3
3 3 7 9
8 1 4 5 9 23 24 30 38
4 4 48 57 51 37 56 31 63 11
0
```

```
Final die face values are 1 1 1 2 6
Impossible
Final die face values are 3 7 9 9
```

## Idea

Each candidate face brings a fixed basket of counts, one per wanted sum.
Choose `r` baskets whose totals match all wanted counts, like filling an order from a fixed menu.

First convolve the known dice into a table of sum counts.
For a wanted sum, the count contributed by face `f` is the table entry at the sum minus `f`.
Then search faces in ascending order, pruning with the largest and smallest remaining contributions.
The first full match is the lexicographically smallest answer.

A flat table of 1001 entries holds the sum counts. Text is read once and written in blocks.

## Why It Works

Four facts prove the search.

1. Convolution counts every choice of one face per known die exactly once.
2. Adding face `f` to the missing die completes wanted sum `v` in `baseWays[v - f]` ways.
3. Counts never decrease during the search, so a total above its target cannot be repaired.
4. With `k` faces left, targets outside the reachable range cannot be met, so the bounds prune safely.

The terms used by the program:

| Term | Meaning |
|---|---|
| `baseWays[sumValue]` | ways to roll `sumValue` with the known dice |
| `weightTable` | contribution of each face to each wanted sum |
| `suffixMaxTable` | largest contribution still available from that face onward |
| `suffixMinTable` | smallest contribution still available from that face onward |
| `currentTotals` | contributions collected so far |
| `countCap` | cap above any wanted count |

A script-generated trace of the first sample case:

```
base nonzeros [(1, 1), (10, 1), (15, 1), (20, 1)]
v  2 count 3 weights(1,2,6) [1, 0, 0] sum 3
v  3 count 1 weights(1,2,6) [0, 1, 0] sum 1
v 11 count 3 weights(1,2,6) [1, 0, 0] sum 3
v 16 count 4 weights(1,2,6) [1, 0, 1] sum 4
v 26 count 1 weights(1,2,6) [0, 0, 1] sum 1
answer (1, 1, 1, 2, 6)
```

Five faces of 1, 1, 1, 2, 6 give exactly the five requested counts. That matches the sample.

## Code

**Bounded search.** Faces ascend, so the first answer is the smallest.

```nim
proc searchFaces(depth, lastFace, remaining, targetTotal: int): bool =
  if remaining == 0:
    for targetIndex in 0 ..< targetTotal:
      if currentTotals[targetIndex] != targetCounts[targetIndex]:
        return false
    return true
  for face in lastFace .. maxFaceValue:
    var possible = true
    for targetIndex in 0 ..< targetTotal:
      let tableIndex = targetIndex * weightStride + face
      let newTotal = currentTotals[targetIndex] + weightTable[tableIndex]
      if newTotal > targetCounts[targetIndex]:
        possible = false
        break
      let restFaces = int64(remaining - 1)
      if newTotal + restFaces * suffixMaxTable[tableIndex] < targetCounts[targetIndex]:
        possible = false
        break
      if newTotal + restFaces * suffixMinTable[tableIndex] > targetCounts[targetIndex]:
        possible = false
        break
    if not possible:
      continue
    for targetIndex in 0 ..< targetTotal:
      currentTotals[targetIndex] += weightTable[targetIndex * weightStride + face]
    chosenFaces[depth] = face
    if searchFaces(depth + 1, face, remaining - 1, targetTotal):
      return true
    for targetIndex in 0 ..< targetTotal:
      currentTotals[targetIndex] -= weightTable[targetIndex * weightStride + face]
  return false
```

The lower bound uses `suffixMaxTable`, and the upper bound uses `suffixMinTable`.
Each level tries at most 50 faces. Backtracking restores every total before the next face.

**Sum convolution.** One pass over reachable sums per face.

```nim
    for sumValue in 0 .. maxDiceSum:
      nextWays[sumValue] = 0'i64
    for sumValue in 0 .. maxDiceSum:
      let ways = baseWays[sumValue]
      if ways == 0'i64:
        continue
      for faceIndex in 0 ..< faceCount:
        let reachedSum = sumValue + dieFaces[faceIndex]
        if reachedSum > maxDiceSum:
          continue
        let combinedWays = nextWays[reachedSum] + ways
        if combinedWays > countCap:
          nextWays[reachedSum] = countCap
        else:
          nextWays[reachedSum] = combinedWays
    swap baseWays, nextWays
```

Twenty dice times twenty faces touch at most 1001 sums each. Capping avoids overflow;
every cap exceeds the largest wanted count. `swap` reuses both flat arrays.

**Weights and bounds.** Built once per case from the wanted sums.

```nim
    for face in 1 .. maxFaceValue:
      let tableIndex = targetIndex * weightStride + face
      if wantedSum >= face and wantedSum - face <= maxDiceSum:
        weightTable[tableIndex] = baseWays[wantedSum - face]
      else:
        weightTable[tableIndex] = 0'i64
    let pastEnd = targetIndex * weightStride + maxFaceValue + 1
    suffixMaxTable[pastEnd] = 0'i64
    suffixMinTable[pastEnd] = countCap
    for face in countdown(maxFaceValue, 1):
      let tableIndex = targetIndex * weightStride + face
      let nextIndex = tableIndex + 1
      if weightTable[tableIndex] > suffixMaxTable[nextIndex]:
        suffixMaxTable[tableIndex] = weightTable[tableIndex]
      else:
        suffixMaxTable[tableIndex] = suffixMaxTable[nextIndex]
      if weightTable[tableIndex] < suffixMinTable[nextIndex]:
        suffixMinTable[tableIndex] = weightTable[tableIndex]
      else:
        suffixMinTable[tableIndex] = suffixMinTable[nextIndex]
    currentTotals[targetIndex] = 0'i64
```

The suffix walk runs from face 50 down to face 1. Resetting `currentTotals` keeps cases independent
after a successful early return.

**Emit.** One line per input set.

```nim
  if searchFaces(0, 1, facesRequired, targetTotal):
    appendOutput("Final die face values are", outputBuffer)
    for faceIndex in 0 ..< facesRequired:
      outputBuffer.add ' '
      outputBuffer.add $(chosenFaces[faceIndex])
    outputBuffer.add '\n'
  else:
    appendOutput("Impossible", outputBuffer)
    outputBuffer.add '\n'
```

The prefix and each face are appended to one buffer. A full block flushes; the tail flushes at exit.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Sum convolution | O(n * f * 1001) per case | 1001 counts |
| Bounded search | pruned walk over faces | flat tables |
| Output | one write per block | block buffer |

All tables keep their capacity between cases.

| Measure | Big O |
|---|---|
| Time | O(n * f * 1001) plus the pruned search |
| Space | O(1001 + m * 52) |

Enumerating all 50^r face lists and testing each one is far slower than one convolution and a pruned walk.
