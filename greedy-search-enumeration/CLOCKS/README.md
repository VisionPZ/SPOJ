# CLOCKS — The Clocks (SPOJ)

<https://www.spoj.com/problems/CLOCKS/>

## Problem

Nine dials sit in a 3 by 3 array, each showing 12, 3, 6 or 9 o'clock (values 0 to 3). Nine moves exist, and each move turns a fixed set of dials 90 degrees clockwise. Find the shortest sequence of moves that returns every dial to 12, and among the shortest sequences the lexicographically smallest one.

Input holds nine numbers 0 to 3, row by row. Output holds the chosen move numbers separated by spaces.

| Item | Bound |
|---|---|
| Dials | 9 |
| Moves | 9 |
| Move repetitions that matter | 0 to 3 each |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
3 3 0
2 2 2
2 1 2
```

The sample output:

```
4 5 8 9
```

The statement also shows a longer valid sequence, but the program must print the shortest one.

## Idea

Think of each move as a stamped ticket: it adds one quarter turn to a fixed list of dials. Stamping the same ticket four times returns every dial to where it started, so only 0, 1, 2 or 3 copies of each ticket matter. That leaves `4^9 = 262144` combinations, small enough to try all of them.

The trick is checking a combination in one shot. Pack the nine dials into nine 5-bit fields of one 64-bit integer. Adding a move never carries from one field into the next because the busiest dial is touched by five moves, so a field never exceeds `3 + 5 * 3 = 18 < 32`. A dial is back at 12 exactly when its field is a multiple of 4, and one bitwise AND with a mask of the low two bits tests all nine fields at once.

Each combination costs `O(1)`, so the whole search is a constant-size loop. Comparing candidate sequences by (length, lexicographic order) keeps the required answer.

The takeaway: four-state dials plus one 64-bit word turn a search into a few million integer additions.

## Why It Works

1. Moves commute and each has order 4, so a game is fully described by counts `c1..c9` with each `ci` in `0..3`.
2. The printed sequence lists move numbers in increasing order. Sorting a valid sequence keeps it valid, and the sorted order is the smallest of its permutations, so counts describe the lexicographically smallest representative.
3. The final dial vector is `start + sum(ci * vi) mod 4`, where `vi` is a move's dial vector. A combination solves the puzzle exactly when every dial is 0 mod 4.
4. Packing dial i into bits `5i..5i+4` makes the sum carry-free, because every field stays below 32.
5. A field is 0 mod 4 exactly when its low two bits are 0, so `(value and dialMask) == 0` tests the whole board.
6. Enumerating all `4^9` count vectors visits every game, and keeping the best by (length, lexicographic order) returns the required sequence.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `startValue` | the nine dials packed into 5-bit fields |
| `moveDelta[m][c]` | c turns of move m, packed the same way |
| `deltaSum` | packed sum of the chosen moves |
| `dialMask` | the low two bits of every field |
| solved | `((startValue + deltaSum) and dialMask) == 0` |
| `isBetter` | shorter sequence first, then lexicographically smaller |

The table names every quantity in the check.

A script trace of the sample with moves 4, 5, 8, 9 follows:

```
start:
  3 3 0
  2 2 2
  2 1 2
after move 4:
  0 3 0
  3 2 2
  3 1 2
after move 5:
  0 0 0
  0 3 3
  3 2 2
after move 8:
  0 0 0
  0 3 3
  0 3 3
after move 9:
  0 0 0
  0 0 0
  0 0 0
```

Four moves reach the goal, and no shorter sequence exists.

## Code

**Packed move vectors.** One turn of a move adds a single bit to each affected field.

```nim
var moveDelta: array[moveCount, array[4, int64]]
for moveIndex in 0..<moveCount:
  var step: int64 = 0
  for clockIndex in moveTable[moveIndex]:
    step += 1'i64 shl (5 * clockIndex)
  for turns in 1..3:
    moveDelta[moveIndex][turns] = moveDelta[moveIndex][turns - 1] + step
```

Each field is 5 bits wide, and a move touches at most five fields once. The table holds the cost of 0 to 3 turns, so the inner loop is one addition.

**Starting board.** The nine dials are read and packed the same way.

```nim
var startValue: int64 = 0
for clockIndex in 0..8:
  startValue += int64(startingDials[clockIndex]) shl (5 * clockIndex)
```

The shift keeps each dial in its own field, matching the move encoding.

**Candidate check.** A mask is a solution when every field is a multiple of 4.

```nim
  if (not haveBest or totalTurns <= bestSequence.len) and
     ((startValue + deltaSum) and dialMask) == 0:
    var sequence: seq[int] = @[]
    for moveIndex in 0..<moveCount:
      for _ in 0..<counts[moveIndex]:
        sequence.add(moveIndex + 1)
    if isBetter(sequence):
      bestSequence = sequence
      haveBest = true
```

The AND keeps the low two bits of every field. The length test skips the sequence build when the combination cannot beat the best.

**Combination walk.** The counts advance like an odometer, and the packed sum follows in `O(1)`.

```nim
  var position = 0
  while position < moveCount:
    if counts[position] < 3:
      deltaSum += moveDelta[position][1]
      inc counts[position]
      inc totalTurns
      break
    else:
      deltaSum -= moveDelta[position][3]
      counts[position] = 0
      totalTurns -= 3
      inc position
```

A wrapped digit subtracts its three turns, so the packed sum always matches the current counts.

**Tie-break.** Shorter wins, then lexicographic order.

```nim
proc isBetter(candidate: seq[int]): bool =
  if not haveBest:
    return true
  if candidate.len != bestSequence.len:
    return candidate.len < bestSequence.len
  for index in 0..<candidate.len:
    if candidate[index] != bestSequence[index]:
      return candidate[index] < bestSequence[index]
  false
```

The first solution always wins, and later ones must be strictly better.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and pack | `O(9)` | `O(9)` |
| Enumerate combinations | `O(4^9)` | `O(9)` |
| Sequence compare | `O(27)` per solution | `O(27)` |

The search size is fixed by the nine moves, not by the input.

| Measure | Big O |
|---|---|
| Time | `O(4^9)` |
| Space | `O(9)` |

A search that re-applies every move to all nine dials per combination still fits, but the packed sum removes that inner loop.
