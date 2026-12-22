# TETRISGM — Game (SPOJ)

<https://www.spoj.com/problems/TETRISGM/>

## Problem

Alice and Bob take turns placing non-overlapping dominoes on copies of 15 fixed tetromino boards. Alice places vertical `1x2` tiles, Bob places horizontal `2x1` tiles, and the first player with no move loses.

Each test case gives 15 non-negative counts, one per fixed board type in the statement diagram. Output `Case #k: Alice` if Alice wins first play under best moves, or `Case #k: Bob` otherwise.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | First line integer `T` (unbounded in statement) |
| Board count per type | `0` to `100` for each of 15 types |
| Judge limit | `1000` ms, `50000` B source |

Because each board has only 4 cells, the game value of every shape is small and fixed before reading input.

The sample case:

```
3
5 4 0 0 0 0 0 0 0 0 0 0 0 0 0
5 5 0 0 0 0 0 0 0 0 0 0 0 0 0
100 100 0 0 0 0 0 0 0 0 0 2 1 0 0
```

```
Case #1: Alice
Case #2: Bob
Case #3: Alice
```

## Idea

Each tetromino acts like a tiny coin bank whose exact combinatorial game value fits on a single line. Instead of simulating board placements, we sum the 15 known values into one integer score, two switch counts, and one parity bit. A full search over hundreds of boards explodes, while this closed-form reduction resolves each test case in constant time.

That single reduction makes `T` test cases run in a single linear pass.

## Why It Works

Conway's combinatorial game theory assigns every disjoint Domineering board an exact additive value.

1. Vertical `1x4` (type 1) equals `+2`, horizontal `1x4` (type 2) equals `-2`.
2. Horizontal skews (types 3, 4) equal `{0 | -1} = -1/2 + (+-1/2)`, and vertical skews (types 5, 6) equal `{1 | 0} = +1/2 + (+-1/2)`.
3. Vertical L/J shapes (types 7, 8) equal `+1/2`, and horizontal L/J shapes (types 9, 10) equal `-1/2`.
4. All four T shapes (types 11 through 14) equal `* = {0 | 0}`, and `* + * = 0`.
5. The `2x2` square (type 15) equals `+-1 = {1 | -1}`.

Doubling every value removes fractions and turns the whole sum into four small integers.

| Term | Meaning |
|---|---|
| `halfScore` | Twice the dyadic number sum across types 1 through 10 |
| `unitSwitchCount` | Number of `+-2` switches (type 15 after doubling) |
| `halfSwitchCount` | Number of `+-1` switches (types 3 through 6 after doubling) |
| `starParity` | Parity of total T shapes (types 11 through 14 mod 2) |

These four integers capture the entire game state of all 15 boards at once.

By the Number Avoidance Theorem, players never play inside the number `halfScore` while any switch or `*` remains. Players alternate claiming the hottest remaining switch: `+-2` first, then `+-1`. The net shift `switchGain` depends only on the parities of `unitSwitchCount` and `halfSwitchCount`.

If `halfScore + switchGain` is positive, Alice wins; if negative, Bob wins. When the sum is zero, the turn after all switches belongs to Alice if `unitSwitchCount + halfSwitchCount` is even. Alice then wins if and only if `starParity` matches `(unitSwitchCount + halfSwitchCount + 1) and 1`.

A script-traced worked example on the sample cases:

```
Case #1: halfScore=4, unit=0, half=0, star=0, gain=0, final=4, expStar=1 -> Alice
Case #2: halfScore=0, unit=0, half=0, star=0, gain=0, final=0, expStar=1 -> Bob
Case #3: halfScore=0, unit=0, half=0, star=1, gain=0, final=0, expStar=1 -> Alice
```

In case 3, the 100 vertical and 100 horizontal bars cancel to zero, leaving one unpaired T shape for Alice.

## Code

**Game-value decomposition and winner check.** This block reduces the 15 counts to the doubled score, switch counts, star parity, and winner.

```nim
  let halfScore =
    4'i64 * (tileCounts[0] - tileCounts[1]) -
    (tileCounts[2] + tileCounts[3]) +
    (tileCounts[4] + tileCounts[5]) +
    (tileCounts[6] + tileCounts[7]) -
    (tileCounts[8] + tileCounts[9])

  let unitSwitchCount = tileCounts[14]
  let halfSwitchCount = tileCounts[2] + tileCounts[3] + tileCounts[4] + tileCounts[5]
  let starParity = (tileCounts[10] + tileCounts[11] + tileCounts[12] + tileCounts[13]) and 1

  var switchGain: int64 = 0
  if (unitSwitchCount and 1) == 1:
    if (halfSwitchCount and 1) == 1:
      switchGain = 1
    else:
      switchGain = 2
  else:
    if (halfSwitchCount and 1) == 1:
      switchGain = 1
    else:
      switchGain = 0

  let finalScore = halfScore + switchGain
  let expectedStarParity = (unitSwitchCount + halfSwitchCount + 1) and 1
  let aliceWins = finalScore > 0 or (finalScore == 0 and starParity == expectedStarParity)
```

Using 64-bit signed arithmetic prevents overflow even beyond the stated `100` count bound. Checking `expectedStarParity` avoids the common bug of assuming `starParity == 1` wins every zero tie.

## Complexity

Every phase runs in linear time over the input size or constant time per test case.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Input byte buffer |
| Per-case reduction | `O(1)` across 15 fixed counts | `15` scalar counters |
| Output | Buffered block writes | `262144` B block buffer |

No recursion, dynamic tables, or per-case allocations happen during the solve loop.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(T)` |
| Space | `O(input bytes)` |

A direct board minimax scales exponentially with the number of boards, while this closed form finishes in `O(1)` per case.
