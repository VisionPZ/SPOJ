# MILAR10 — Ingenious Metro (SPOJ)

<https://www.spoj.com/problems/MILAR10/>

## Problem

A metro line has teletransporters at some stations. Pressing the key of a teletransporter at position t sends a user from station x to station 2t - x, the mirror image of x about t. For each query, decide whether some sequence of presses moves the user from station S to station D.

Input holds several test cases. Each case starts with T (teletransporters) and Q (queries), then T distinct positions, then Q lines each with a start and a destination. A final line `0 0` ends the file. For each case print one line with `Y` or `N` per query, separated by spaces.

| Item | Bound |
|---|---|
| Teletransporters per case | 1 to 100000 |
| Queries per case | 1 to 10 |
| Station positions | -10000000 to 10000000 |
| Test cases | until the `0 0` line |
| Judge limit | 0.806 s to 1 s, 1536 MB, 50000 B source |

A single pass over the positions of each case drives the design.

The sample input:

```
1 1
-2
-6 2
5 2
10 20 30 40 50
10 15
20 40
5 3
0 5 -3 -8 4
-1 499
4 237
-1 -591
0 0
```

The sample output:

```
Y
N Y
Y N Y
```

## Idea

Think of each teletransporter as a mirror on a number line: pressing its key flips your station to the other side.

Two flips make a slide. Mirroring about `t_j` and then about `t_i` moves every station by `2 * (t_i - t_j)`. So the reachable slides are exactly the multiples of `2 * g`, where `g` is the gcd of the distances between teletransporters. One extra flip also gives the mirror image of the start.

The program reads the positions once, folds their distances into `g` with Euclid's algorithm, then answers each query with one divisibility test. The cost is `O(T log V)` per case for the gcd pass and `O(1)` per query. A graph search over stations would wander an unbounded line, so the gcd shortcut is what makes it fast.

The takeaway: reflections generate translations, and a gcd describes them all.

## Why It Works

1. Pressing key `j` is a mirror: station x moves to `2 * t_j - x`.
2. Two mirrors compose into a slide: about `t_j` then `t_i` adds `2 * (t_i - t_j)` to every station.
3. Repeated slides reach exactly the multiples of `2 * g`, where `g` is the gcd of all pairwise distances.
4. From S the user reaches `S + 2 * g * k` and `(2 * base - S) + 2 * g * k`, for any teletransporter `base`.
5. With one teletransporter `g` is 0, so only S and its mirror are reachable.
6. A query is `Y` exactly when D minus one of those two representatives is a multiple of `2 * g`. A zero-remainder test needs no sign handling.

| Term | Meaning |
|---|---|
| `g` | gcd of the distances between teletransporters |
| `period` | `2 * g`, the step between reachable stations |
| `base` | position of one teletransporter |
| `2 * base - S` | the mirror image of the start |
| `(D - X) mod period` | zero when D and X share a reachable class |

The table names the quantities that the gcd pass and the query test use.

A script-generated trace:

```
positions [0, 5], query 1 -> 11
  station residues modulo 10: [1, 9]
  11 mod 10 = 1
  answer: Y
positions [0, 5], query 1 -> 3
  station residues modulo 10: [1, 9]
  3 mod 10 = 3
  answer: N
positions [0, 10, 30], query 4 -> 24
  station residues modulo 60: [4, 16, 24, 36, 44, 56]
  24 mod 60 = 24
  answer: Y
```

The trace lists the station residues reachable from the start. A destination is `Y` when its residue is in that set.

## Code

**Input accumulation.** One bulk buffer, filled line by line.

```nim
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

Appending a space after every line turns all newlines into one separator. The buffer costs one pass over the input.

**Integer scanner.** A hand scanner with a sign branch.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

The scanner skips any separator and keeps the sign, because positions can be negative. It walks the buffer once and allocates nothing.

**Gcd.** Euclid's algorithm on two integers.

```nim
proc greatestCommonDivisor(left: int, right: int): int =
  var first = left
  var second = right
  while second != 0:
    let remainder = first mod second
    first = second
    second = remainder
  first
```

Each step shrinks the pair, so the loop runs `O(log V)` times.

**Gcd pass.** Fold every distance into one value.

```nim
  var basePosition = 0
  var positionGcd = 0
  for index in 0..<teleporterCount:
    let position = nextInt()
    if index == 0:
      basePosition = position
    else:
      positionGcd = greatestCommonDivisor(positionGcd, abs(position - basePosition))
```

The first position becomes `basePosition`, and every later distance joins the gcd. The pass costs `O(T log V)` and keeps two integers.

**Query test.** Two cosets, one divisibility check each.

```nim
    if positionGcd == 0:
      reachable = destinationStation == startStation or
                  destinationStation == 2 * basePosition - startStation
    else:
      let period = 2 * positionGcd
      reachable = (destinationStation - startStation) mod period == 0 or
                  (destinationStation - (2 * basePosition - startStation)) mod period == 0
```

A zero gcd means a single teletransporter, so only the start and its mirror count. Otherwise the destination must match the start or the mirror modulo `period`. Only a zero remainder matters, so negative values need no normalization.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Gcd pass | `O(T log V)` per case | `O(1)` extra |
| Queries | `O(Q)` per case | `O(1)` extra |
| Output | `O(total answers)` | one block buffer |

The input buffer dominates memory; the algorithm state is a few integers.

| Measure | Big O |
|---|---|
| Time | `O(total input size)` |
| Space | `O(total input size)` |

A per-query graph search over stations has no finite bound, because the metro line is infinite in both directions.
