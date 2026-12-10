# RNUMBER — Random Number (SPOJ)

<https://www.spoj.com/problems/RNUMBER/>

## Problem

Turn a binary fraction into the lexicographically numbered non-decreasing sequence that satisfies `p <= u(p) <= M`.

Input: `K`, then per dataset `M N` and a line `0.b(1)b(2)...`. Output: the chosen sequence, with three-character numbers, at most 20 per line.

| Item | Bound |
|---|---|
| Datasets `K` | at most 10 |
| `N`, `M` | 1 <= N <= M <= 200 |
| Binary digits | 1 to 400 |
| Answer size | up to 10^400, far beyond 64-bit |
| Judge limit | 685 ms, 1536 MB |

The 400-digit rank drives the design: arithmetic must handle hundreds of decimal digits.

The sample case:

```
1
4 3
0.01101101011110010001101010001011010
```

```
  2   2   4
```

## Idea

Count sequences that start with each possible value, then walk down the rank one position at a time. Think of a library shelf: the count on each spine tells you how many books lie past it, so you pick the shelf that contains your book number.

The program builds a table `bellman[i]`, the number of valid continuations starting at value `i`. It bisects the rank interval `[1, T]` once per input bit. Then, for each sequence position, it subtracts whole blocks of counts until the rank falls inside the next block. Each bit costs one big-integer add and halve; each sequence position costs a walk over at most `M` values, rewritten after each choice. Enumerating all sequences would cost T steps, where T has hundreds of digits.

Takeaway: count continuations first, then spend the rank like exact change.

## Why It Works

Three facts carry the proof.

1. `bellman[i] = sum(bellman[j])` for `j >= i`, with `bellman[j] = 1` when the remaining length leaves only value `j`.
2. Each input bit halves the integer interval `[A, B]`; zero keeps the lower half, one keeps the upper half.
3. At a position, choosing value `v` consumes `bellman[v]` ranks, so the rank lands in the block for the right value.

| Term | Meaning |
|---|---|
| `bellman[i]` | continuations of remaining length starting at value `i` |
| `low`, `high` | current rank interval during bisection |
| `number` | decoded rank, one-based |
| `cumulative` | ranks consumed by values tried so far |
| `currentValue` | value chosen for the current position |

The table shows that the rank and the continuation counts are the only large values.

A script-traced example from `gen.py` uses `M = 4`, `N = 3`:

```
bellman: [1:5, 2:5, 3:3, 4:1]     T = 14
bits 0.0110... decode to rank 6
position 1: skip bellman[1]=5, rank 1, choose 2
position 2: skip bellman[2]=4, rank 1, choose 2
position 3: skip bellman[2], bellman[3], choose 4
answer: 2 2 4
```

The trace matches the sample output.

## Code

**Big-integer type.** Limbs hold four decimal digits each, so 130 limbs carry over 500 digits.

```nim
type BigCount = object
  limbCount: int
  limbs: array[0 .. maxLimbs, int]
```

Native 64-bit integers overflow at rank 10^400. The fixed array avoids per-dataset allocation.

**Addition.** Carries continue past the longer operand until none remain.

```nim
proc addNumbers(left: var BigCount, right: var BigCount, result: var BigCount) =
  var carry = 0
  var position = 0
  let lastPosition = if left.limbCount > right.limbCount: left.limbCount else: right.limbCount
  while position <= lastPosition or carry > 0:
    var total = carry
    if position <= left.limbCount: total += left.limbs[position]
    if position <= right.limbCount: total += right.limbs[position]
    result.limbs[position] = total mod limbBase
    carry = total div limbBase
    position += 1
  result.limbCount = position - 1
  while result.limbCount > 0 and result.limbs[result.limbCount] == 0: result.limbCount -= 1
```

The final carry is what makes `8940 + 9540` produce a new high limb. Without it, counts above 9999 lose their leading digits.

**Count table.** Each entry sums the entries to its right, built once per dataset.

```nim
  for position in sequenceLength .. maxValue: setSmall(bellman[position], 1)
  for position in countdown(sequenceLength - 1, 1):
    setSmall(bellman[position], 0)
    var descending = maxValue - 1
    while descending >= position:
      addNumbers(bellman[descending], bellman[descending + 1], bellman[descending])
      descending -= 1
```

The outer bound is `N-1` down to 1. Reusing each updated entry keeps the recurrence in place.

**Bit decoding.** Each binary digit selects one half of the rank interval.

```nim
  var bit = nextBinaryDigit(inputData, scanPos)
  while bit >= 0 and compareNumbers(low, high) != 0:
    if bit == 0:
      addNumbers(low, high, high)
      halveNumber(high, high)
    else:
      addNumbers(high, low, low)
      halveNumber(low, low)
      addNumbers(low, one, low)
    bit = nextBinaryDigit(inputData, scanPos)
```

The loop stops once both ends match, so extra bits cannot change the rank. The line after the loop consumes the rest of the binary token.

**Unranking.** One walk per position, then the table is rewritten for the next position.

```nim
  for position in 1 .. sequenceLength:
    setSmall(cumulative, 0)
    dec currentValue
    while compareNumbers(number, cumulative) == 1:
      inc currentValue
      addNumbers(cumulative, bellman[currentValue], cumulative)
    if position mod 20 != 1: outputBuffer.add ' '
    appendPadded(currentValue)
    subtractNumbers(cumulative, bellman[currentValue], cumulative)
    subtractNumbers(number, cumulative, number)
    if position mod 20 == 0: appendOutput("\n")
    var rewrite = position
    while rewrite < maxValue:
      subtractNumbers(bellman[rewrite], bellman[rewrite + 1], bellman[rewrite])
      inc rewrite
```

The rewrite turns each `bellman[j]` into the count starting exactly at `j`. `appendPadded` gives each number three characters, and newlines come every 20 numbers.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Count table | N times M big-integer additions | M big integers |
| Bit decoding | 400 halvings of a 500-digit value | three big integers |
| Unranking | N walks over at most M values | one big integer per walk |
| Output | one write per 256 KiB block | block buffer |

The table shows that the count table and the unranking both scale with M and N.

| Measure | Big O |
|---|---|
| Time | O(M*N + p*D + N*M) limb operations, D about 50 limbs |
| Space | O(M*D) |

Enumerating every valid sequence would take T steps, where T has up to 400 digits. Counting continuations makes the work depend only on M, N and p.
