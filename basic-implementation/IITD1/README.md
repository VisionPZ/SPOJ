# IITD1 — Another Sorting Algorithm (SPOJ)

<https://www.spoj.com/problems/IITD1/>

## Problem

A strange sorting routine walks a sequence and, whenever a later value is smaller than the current front value, reverses the whole stretch between them. A second loop then reverses a shrinking run of prefixes. Count how many times the innermost swap exchanges two entries.

The input is one sequence. The first line gives its length N, and the next N lines give the values Seq[0] to Seq[N-1], one per line. The output is a single number, the total number of swap calls.

| Item | Bound |
|---|---|
| N | 1 to 4000 |
| Seq[i] | 0 to 1,000,000,000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The table gives the statement bounds and the judge limits.

The sample input:

```
5
1
2
3
4
5
```

The sample output:

```
4
```

## Idea

The first inner loop is a selection pass in disguise. Each time it meets a smaller value it flips the front of the tail. That flip brings the smaller value to position i, so position i ends the pass holding the smallest remaining value.

The move is like flipping a stack of pancakes. The whole top block turns over, and the swap count is half its height, rounded down. A reversal of a stretch of length L costs floor(L / 2) swaps. The sample decides how `(i+j-1)/2` is read: with half-up rounding the ascending sample would count 6 swaps, but the judge's answer is 4, so the division is integer floor.

Every reversal in one pass shares the same left end, so their combined effect is a single permutation of one block. The program builds that permutation and applies it in one linear sweep. The second loop reverses prefixes of shrinking length, so each reversal finalizes one position at the right end. Peeling from the right gives a fixed tail permutation.

The cost is O(N) work per position, so O(N^2) overall. A direct simulation reverses a stretch for every record low, which reaches O(N^3) on a decreasing sequence.

The takeaway: track the combined permutation, not each individual swap.

## Why It Works

1. A reversal from i to j calls swap floor((j - i + 1) / 2) times, once per mirrored pair.
2. In the first inner loop the value at position i strictly drops after each reversal. The loop ends with the smallest tail value at i.
3. Every reversal in that loop starts at i, so they compose into one permutation of the block from i to the last record low.
4. For the block order after m reversals, the recurrence is the reverse of the newly covered piece followed by the reverse of the previous order. That recurrence fills the block from both ends.
5. In the second loop the reversal length shrinks by one each time, so the element at the right end never moves again. Peeling it off leaves a fixed tail permutation.
6. Positions finalize from left to right, so N linear passes settle the whole sequence.

The table names the quantities used by the code:

| Term | Meaning |
|---|---|
| `recordHigh` | tail positions holding a strict new minimum |
| `chunkLow`, `chunkHigh` | source range of one reversed piece |
| `chunkReversed` | reads a piece backwards when set |
| `flip` | reads the whole piece list backwards when set |
| `loop2Prefix` | precomputed swap total for the tail loop |

Each name is a plain array or flag in the program.

A script trace for the sequence 3 1 2 5 4:

```
sequence 3 1 2 5 4
i=0 record lows at [1] loop1 swaps 1 loop2 swaps 2 total 3
i=1 record lows at none loop1 swaps 0 loop2 swaps 1 total 4
i=2 record lows at none loop1 swaps 0 loop2 swaps 0 total 4
i=3 record lows at [4] loop1 swaps 1 loop2 swaps 0 total 5
i=4 record lows at none loop1 swaps 0 loop2 swaps 0 total 5
answer 5
```

At i=0 the single reversal of length 2 costs one swap, while the tail loop adds two more.

## Code

**Integer scanner.** It reads the whole input once, then walks it by index.

```nim
proc nextInt(data: string, scanPos: var int): int =
  while scanPos < data.len and (data[scanPos] < '0' or data[scanPos] > '9') and data[scanPos] != '-':
    inc scanPos
  var sign = 1
  if scanPos < data.len and data[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < data.len and data[scanPos] >= '0' and data[scanPos] <= '9':
    value = value * 10 + (int(data[scanPos]) - 48)
    inc scanPos
  result = sign * value
```

Skipping non-digits makes spaces, tabs, CRLF and blank lines harmless.

**Record lows and their swap cost.** One linear scan of the tail.

```nim
    var runningMin = currentArray[leftIndex]
    var recordCount = 0
    for rightIndex in (leftIndex + 1)..<elementCount:
      if runningMin > currentArray[rightIndex]:
        recordHigh[recordCount] = rightIndex
        inc recordCount
        runningMin = currentArray[rightIndex]

    for recordIndex in 0..<recordCount:
      totalSwaps += int64((recordHigh[recordIndex] - leftIndex + 1) div 2)
```

A strict comparison keeps equal values from triggering a reversal, and the sum uses 64-bit arithmetic.

**Building the combined reversal order.** Pieces enter from alternating ends.

```nim
    var flip = false
    for recordIndex in 1..recordCount:
      flip = not flip
      var lowIndex = leftIndex + 1
      if recordIndex >= 2:
        lowIndex = recordHigh[recordIndex - 2] + 1
      let highIndex = recordHigh[recordIndex - 1]
      if not flip:
        inc backPointer
        chunkLow[backPointer] = lowIndex
        chunkHigh[backPointer] = highIndex
        chunkReversed[backPointer] = 0
      else:
        dec frontPointer
        chunkLow[frontPointer] = lowIndex
        chunkHigh[frontPointer] = highIndex
        chunkReversed[frontPointer] = 1
    flip = not flip
```

Each piece is a source range, so the order costs O(1) per piece.

**Applying the order.** One write per position of the block.

```nim
    for arrayIndex in 0..<elementCount:
      nextArray[arrayIndex] = currentArray[arrayIndex]
    var placeIndex = leftIndex
    for orderPosition in 0..<orderCount:
      nextArray[placeIndex] = currentArray[orderIndex[orderPosition]]
      inc placeIndex
```

The copy keeps untouched positions, and the loop writes the block from its source order.

**Peeling the tail loop.** Each step fixes one position on the right.

```nim
    if suffixLength >= 2:
      var lowIndex = 0
      var highIndex = suffixLength - 1
      var position = suffixLength - 1
      var takeHigh = true
      while position >= 2:
        if takeHigh:
          peelOrder[position] = highIndex
          dec highIndex
        else:
          peelOrder[position] = lowIndex
          inc lowIndex
        takeHigh = not takeHigh
        dec position
      if ((suffixLength - 2) mod 2) == 1:
        peelOrder[0] = highIndex
        peelOrder[1] = lowIndex
      else:
        peelOrder[0] = lowIndex
        peelOrder[1] = highIndex
      for offset in 0..<suffixLength:
        orderIndex[offset] = nextArray[leftIndex + 1 + offset]
      for offset in 0..<suffixLength:
        nextArray[leftIndex + 1 + offset] = orderIndex[peelOrder[offset]]
```

The two remaining elements go to the front in the order the flip flag dictates.

**Output.** One buffered write.

```nim
  var outputBuffer = ""
  outputBuffer.add $totalSwaps
  outputBuffer.add '\n'
  stdout.write outputBuffer
```

The answer can exceed 32 bits, so it is printed from a 64-bit value.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan | O(N) | O(N) |
| Record lows and swap sum | O(N) per position | O(N) |
| Build and apply the block order | O(N) per position | O(N) |
| Tail peel | O(N) per position | O(N) |

Every phase is linear, and the last three run once per position.

| Measure | Big O |
|---|---|
| Time | O(N^2) |
| Space | O(N) |

A direct simulation reverses a stretch for each record low, which reaches O(N^3) on a decreasing sequence.
