# NUMGAME — Number Game (SPOJ)

<https://www.spoj.com/problems/NUMGAME/>

## Problem

Two positive whole numbers sit on a board, and two players take turns. A move replaces one number by itself minus a positive multiple of the other. A player who makes a number reach zero or less loses. Given a rectangle of starting pairs, count how many pairs are wins for the player who moves first.

Input starts with the number of test cases T. Each case gives four integers A1 A2 B1 B2, the inclusive ranges for the two starting numbers. Output is one line per case, `Case #x: y`, where y is the number of winning pairs with A1 ≤ A ≤ A2 and B1 ≤ B ≤ B2.

| Item | Bound |
|---|---|
| Test cases T | 1 to 250 |
| A and B | 1 to 1,000,000 |
| Range width | A2 - A1 and B2 - B1 at most 999,999 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The width bound is the one that matters: a per-pair scan can touch 10^12 pairs, so the count must be computed per A, not per pair.

The sample input:

```
3
5 5 8 8
11 11 2 2
1 6 1 6
```

The sample output:

```
Case #1: 0
Case #2: 1
Case #3: 20
```

## Idea

Think of the two numbers as two sticks. Each move folds the longer stick over the shorter one as many times as it still stays positive, like Euclid's algorithm. The aha: the game has a clean boundary, and that boundary is the golden ratio φ = 1.618..., so a position is losing exactly when the larger number is less than φ times the smaller.

With smaller s and larger l, if l ≥ 2s the mover can land on a losing position, so the position is a win. If s < l < 2s only one safe move exists, so the outcome flips. Induction on that rule shows losing iff l/s < φ.

Counting then means: for each A, count B strictly between A/φ and φA, clamp to [B1, B2], and add. The program sums those counts with prefix sums of `floor(φA)` and binary-searched split points, at `O(log max)` per case. Rechecking every B for every A would cost `O(rangeA * rangeB)`, up to 10^12 steps.

The takeaway: a two-number subtraction game collapses to a ratio test, and a ratio test collapses to a range count.

## Why It Works

1. `(s, s)` is the only position with no safe move, so it is losing.
2. If `l ≥ 2s`, the mover can reach either `(s, l mod s)` or `(s, l mod s + s)`. Two consecutive positions in that chain cannot both be wins.
3. If `s < l < 2s`, the only safe move is `(l - s, s)`, so the outcome flips.
4. By induction on 2 and 3, a position is losing exactly when `l < φ·s`.
5. The golden ratio satisfies `φ = 1 + 1/φ`, which is what makes the flip intervals nest between powers of φ.
6. For a fixed A, the losing B values form the open interval `(A/φ, φA)`, so clamping it to `[B1, B2]` counts them exactly.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `beattyPhi(A)` | `floor(φ·A)`, the upper edge of the losing band |
| `hValue(A)` | `floor(A/φ) = beattyPhi(A) - A`, the left edge minus one |
| `totalPositions` | all pairs in the rectangle |
| `losingPositions` | pairs with `larger < φ·smaller` |
| answer | `totalPositions - losingPositions` |

The table names the quantities the code computes.

A script trace for the third sample case, A and B in [1, 6]:

```
A=1: floor(phi*A)=1, B in [1,1] -> 1 losing
A=2: floor(phi*A)=3, B in [2,3] -> 2 losing
A=3: floor(phi*A)=4, B in [2,4] -> 3 losing
A=4: floor(phi*A)=6, B in [3,6] -> 4 losing
A=5: floor(phi*A)=8, B in [4,6] -> 3 losing
A=6: floor(phi*A)=9, B in [4,6] -> 3 losing
losing total 16 winning 20
```

The six per-A counts sum to 16 losing pairs, and 36 - 16 = 20 matches the sample answer.

## Code

**Exact Beatty value.** `floor(φ·A)` comes from an integer square root, so no float rounding can shift a boundary.

```nim
proc floorSqrt(value: int64): int64 =
  if value <= 0:
    return 0
  var root = int64(sqrt(float(value)))
  while (root + 1) * (root + 1) <= value:
    inc root
  while root * root > value:
    dec root
  root

proc beattyPhi(index: int): int64 =
  let position = int64(index)
  (position + floorSqrt(5 * position * position)) div 2
```

The float estimate is corrected in both directions, so the result is exact for every index up to 10^6.

**Prefix table.** One pass fills the prefix sums up to the largest bound any case uses.

```nim
for index in 1..largestBound:
  prefixF[index] = prefixF[index - 1] + beattyPhi(index)
searchHigh = largestBound + 1
```

Small inputs stop early, and binary searches stay inside the filled window.

**Clamped band sum.** The first region counts `floor(φA) - B1 + 1` per A while both edges are inside the rectangle.

```nim
  let oneEnd = min(a2, min(firstAboveB, firstHReachB) - 1)
  if oneEnd >= a1:
    let oneStart = max(a1, firstFGe(int64(b1)))
    if oneStart <= oneEnd:
      let itemCount = int64(oneEnd - oneStart + 1)
      losing += sumF(oneStart, oneEnd) - itemCount * (int64(b1) - 1)
```

The remaining regions are a constant band, the exact triangle `A`, and a decreasing tail; each is summed with the prefix table.

**Answer line.** Each case prints its index and the winning count.

```nim
  let totalPositions = int64(rightA[caseIndex] - leftA[caseIndex] + 1) *
                       int64(rightB[caseIndex] - leftB[caseIndex] + 1)
  let losingPositions = countLosing(leftA[caseIndex], rightA[caseIndex],
                                    leftB[caseIndex], rightB[caseIndex])
```

`totalPositions` reaches 10^12, so the arithmetic is 64-bit.

## Complexity

The phases split into one shared precompute and a cheap step per case.

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Beatty precompute | O(max bound) | O(max bound) |
| Each case | O(log max bound) | O(1) |
| Output | O(output bytes) | O(output bytes) |

The table shows the precompute is paid once, not per case.

| Measure | Big O |
|---|---|
| Time | O(M + T log M) |
| Space | O(M) |

M is the largest coordinate, 10^6. Scanning every pair in a case is O(rangeA · rangeB), which can reach 10^12 and is why the prefix table matters.
