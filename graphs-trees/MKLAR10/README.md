# MKLAR10 — Kids' Wishes (SPOJ)

<https://www.spoj.com/problems/MKLAR10/>

## Problem

A class of K kids sits in one circle, so every kid has one neighbor on the left and one on the right. W wishes each ask that two named kids sit side by side, and no kid asks for more than two different neighbors. Decide whether one seating can satisfy every wish.

Input holds several test cases. Each case starts with K and W, then W lines with two distinct kid numbers. A final `0 0` line closes the input, and the program also stops at end of file.

For each case, print one line with `Y` when a circle exists and `N` otherwise.

| Item | Bound |
|---|---|
| Kids K | 3 to 10^9 |
| Wishes W | 0 to 10^5 |
| Wish endpoints | two distinct kids, at most two different neighbors per kid |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
4 3
2 3
1 3
2 1
1000000000 0
3 6
3 2
2 1
1 2
1 3
2 3
3 1
0 0
```

The sample output:

```
N
Y
Y
```

## Idea

Draw one dot per kid and one line per wish. Since no kid wishes for more than two neighbors, the picture is a set of open paths and closed loops. A circle seating is itself one big closed loop through all K kids, so the question becomes: does the wish picture fit inside that loop?

The aha moment, in everyday words: a closed wish loop has already sealed both hands of every kid in it, so nothing else can squeeze in. Such a loop must therefore be the whole circle, and its length must equal K. Open paths never seal anything, so they can always be threaded into the circle, with the kids who made no wish filling the gaps.

The algorithm is a component walk. Collapse duplicate wishes, reject any kid with more than two different neighbors, walk each connected piece once, and mark it as a path or a cycle. One cycle is fine only when its size is K. The walk costs O(W) per case after O(W log W) sorting.

The naive way tries every seating of K kids, which is K! arrangements. That is hopeless past a dozen kids even though nearly all of them are equivalent.

The takeaway: only a closed wish loop constrains the answer, and it must span every kid.

## Why It Works

1. Each kid has at most two wished neighbors, so every connected piece of the wish picture is a path or a cycle.
2. A circle seating is a cycle through all K kids, and every wish must be one of its edges. Extra neighboring pairs are allowed.
3. In a cycle piece every kid already has two wished neighbors, so both of its circle neighbors are fixed. The piece is sealed and fits only when it holds all K kids.
4. In a path piece the two ends still need a circle neighbor. Line the paths up in any order, join their ends around the circle, and place the unwished kids in the gaps. With K at least 3 there is always room.
5. Two wish lines between the same pair describe the same neighbor, so collapsing duplicates keeps the neighbor count honest.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `degree[kidIndex]` | number of different wished neighbors |
| cycle piece | connected piece where every kid has degree 2 |
| `cycleSize` | number of kids inside that piece |
| answer | `Y` when `cycleCount == 0`, else `cycleSize == kidCount` |

The table names the quantities in the walk.

A script trace on four small cases:

```
K=6 wishes=[(1, 2), (2, 3), (4, 5)]
  components: [('path', [1, 2, 3]), ('path', [4, 5])]
  answer: Y
K=5 wishes=[(1, 2), (2, 3), (3, 1)]
  components: [('cycle', [1, 2, 3])]
  answer: N
K=3 wishes=[(1, 2), (2, 3), (3, 1)]
  components: [('cycle', [1, 2, 3])]
  answer: Y
K=4 wishes=[(1, 2), (2, 3), (3, 1)]
  components: [('cycle', [1, 2, 3])]
  answer: N
```

In the first case the circle 1 2 3 6 4 5 satisfies both paths. In the second a triangle seals three kids while K is 5, so the answer is N. In the third the triangle is the whole circle, so the answer is Y. In the fourth the same triangle cannot cover four kids.

## Code

**Input and scanner.** One buffer holds all of stdin, and `nextInt` walks it.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

Every non-digit is skipped, so spaces, tabs, CRLF and blank lines all parse. Leading zeros cost nothing, and no sign branch is needed because kid numbers are positive.

**Edge keys.** One wish becomes one 64-bit key with the smaller kid first.

```nim
    edgeKeys[wishIndex] = int64(lowKid) * edgeBase + int64(highKid)
```

`edgeBase` is 10^9 + 1, larger than every legal kid number, so each unordered pair maps to a single key. Sorting puts duplicate wishes next to each other.

**Collapsing duplicates.** A run of equal keys shrinks to one.

```nim
    if uniqueEdgeCount == 0 or currentKey != lastEdgeKey:
      edgeKeys[uniqueEdgeCount] = currentKey
      inc uniqueEdgeCount
      lastEdgeKey = currentKey
```

The compaction happens in place, so memory stays at W keys.

**Degrees and neighbors.** Each kid gets two neighbor slots.

```nim
    if degree[lowIndex] == 0:
      firstNeighbor[lowIndex] = highIndex
    elif degree[lowIndex] == 1:
      secondNeighbor[lowIndex] = highIndex
    inc degree[lowIndex]
```

Two slots per kid suffice. A third edge is not stored, and the degree check rejects that case.

**Component walk.** An explicit stack visits each kid once.

```nim
    if not hasDegreeOne:
      inc cycleCount
      cycleSize = componentSize
```

A piece with no kid of degree 1 has no loose end, so it is a cycle. Any other piece is a path.

**Decision.** No cycle always fits, and one cycle fits only when it spans all kids.

```nim
  if cycleCount == 0:
    return true
  cycleCount == 1 and cycleSize == kidCount
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and parse | O(input bytes) | O(input bytes) |
| Sort wishes | O(W log W) | O(W) |
| Sort kids | O(W log W) | O(W) |
| Component walk | O(W) | O(W) |
| Output | O(cases) | O(cases) |

The table shows every phase is linear or near linear in W.

| Measure | Big O |
|---|---|
| Time | `O(total input + W log W per case)` |
| Space | `O(max W per case)` |

Trying every seating is O(K!), which is why the component view matters.
