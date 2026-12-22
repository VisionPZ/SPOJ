# MHLAR10 — Hyperactive Girl (SPOJ)

<https://www.spoj.com/problems/MHLAR10/>

## Problem

A day is the closed stretch of time from 0 to M. Helen lists N activities, each covering a closed span [S, F], and wants the number of inclusion-minimal groups of activities whose union is the whole day. Print that count modulo 10^8.

Input: repeated cases. Each case starts with M and N, then N lines with S and F. A line with two zeros ends the input. Output: one integer per case.

| Item | Bound |
|---|---|
| Day length M | 1 to 10^9 |
| Activities per case N | 1 to 100 |
| Coordinates S, F | 0 to M, with S < F |
| Judge limit | 1 s, 1536 MB |
| Source limit | 50000 bytes |

M reaches 10^9, so no array can be indexed by time. The design works on the sorted activity list instead.

Sample:

```
8 7
0 3
2 5
5 8
1 3
3 6
4 6
0 2
1 1
0 1
2 1
0 1
0 0
```

```
4
1
0
```

## Idea

Think of shingles on a roof: a shingle earns its place only if some strip of it stays uncovered by the other shingles.

Sort the activities by start, then by finish. A minimal cover is a chain in that order where starts and finishes both strictly grow, each activity touches or overlaps the next, and each activity owns a private moment. The private-moment rule has a local form. For three chain neighbors A, B, C, activity B is needed exactly when A finishes before C starts.

The algorithm is a DP over the last two activities of the chain. `pairCount` records how many chains end with a given pair. For each last activity, a running sum over previous activities whose finish is before the next start prices every extension in constant time after one sort. Cost is O(n^2 log n) per case. Checking all 2^n activity subsets is the naive alternative, and it is hopeless at N = 100.

Takeaway: sort once, then count chains with a two-activity state.

## Why It Works

1. Moment 0 is covered only by an activity with S = 0, and moment M only by one with F = M. Every cover starts at 0 and ends at M.
2. Sort a minimal cover by start. A contained activity could be removed, so starts and finishes both strictly increase.
3. The union has no hole, so each activity starts at or before the previous finish.
4. The private moments of activity j lie between the finish of j-1 and the start of j+1. Activity j is essential exactly when that gap is nonempty.
5. For the first activity the rule reduces to "the second starts after 0". For the last activity it holds automatically.
6. Every minimal subset has one sorted order, so counting chains counts subsets once.

| Term | Meaning |
|---|---|
| `leftBound`, `rightBound` | start and finish of each sorted activity |
| `pairCount` | chains whose last two activities are a given pair |
| `runningSum` | sum of `pairCount` over activities that end before the next start |
| `answerModulus` | 10^8, applied at every addition |

The table turns the private-moment rule into the loop guard.

Worked example, printed by a script:

```
day M = 5 activities: (0,3) (2,5) (0,2) (2,3) (3,5)
sorted: (0,2) (0,3) (2,3) (2,5) (3,5)
minimal covers:
  (0,2) (2,3) (3,5)
  (0,2) (2,5)
  (0,3) (2,5)
  (0,3) (3,5)
count = 4
```

Each cover keeps every activity busy: dropping any one of them opens a gap. The DP counts the same four chains.

## Code

**Bulk reader and integer scanner.** Input arrives once into one buffer, then a digit walk parses it.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner costs one pass over the input bytes. It skips spaces, tabs, carriage returns and blank lines for free.

**Seed a chain with its first two activities.** The first activity must start at 0; the second must start later, overlap it, and reach farther.

```nim
    for previousIndex in 0..<lastIndex:
      if leftBound[previousIndex] == 0 and leftBound[lastIndex] > 0 and
         leftBound[lastIndex] <= rightBound[previousIndex] and
         rightBound[lastIndex] > rightBound[previousIndex]:
        pairCount[previousIndex][lastIndex] =
          (pairCount[previousIndex][lastIndex] + 1) mod answerModulus
```

The start check `leftBound[lastIndex] > 0` is what keeps the first activity essential. The overlap check keeps the day connected.

**Extend a chain to the next activity.** Strict growth on both ends rejects contained activities.

```nim
      if leftBound[nextIndex] > leftBound[lastIndex] and
         rightBound[nextIndex] > rightBound[lastIndex] and
         leftBound[nextIndex] <= rightBound[lastIndex]:
        pairCount[lastIndex][nextIndex] =
          (pairCount[lastIndex][nextIndex] + runningSum) mod answerModulus
```

The three guards mean: new start, new finish, and no hole before the next activity.

**Charge each extension through the running sum.** Previous activities are ordered by finish, so the pointer moves forward once each.

```nim
      while pointer < orderedLength and
            orderedByRight[pointer][0] < leftBound[nextIndex]:
        runningSum = (runningSum + pairCount[orderedByRight[pointer][1]][lastIndex]) mod answerModulus
        inc pointer
```

A strict `<` here is the private-moment rule: an activity that ends exactly where the next starts still leaves no private moment for the middle one.

## Complexity

One case costs a sort plus a quadratic DP, and every sum is reduced modulo 10^8.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Sort activities | O(n log n) per case | O(n) |
| Seed pairs and collect full covers | O(n^2) per case | O(n^2) |
| Extend chains | O(n^2 log n) per case | O(n^2) |
| Write output | O(cases) | O(output bytes) |

The pair table dominates memory, and the per-case sort inside the extension loop dominates time.

| Measure | Big O |
|---|---|
| Time | O(total cases * n^2 log n) |
| Space | O(n^2) plus the input and output buffers |

A subset enumeration would cost O(2^n) per case; the chain DP replaces it with polynomial work.
