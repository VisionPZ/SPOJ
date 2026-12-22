# ADV04A1 — Tower Game (Hard) (SPOJ)

<https://www.spoj.com/problems/ADV04A1/>

## Problem

Each tower is a stack of black (Daniel) and white (Max) blocks. On your turn you remove one of your own blocks together with every block above it. A player with no move loses, and Daniel moves first. Decide who wins with perfect play.

Input gives `t`, then for each test `n` and `n` strings of `B`/`W`, one per tower, listed bottom to top. Output is `Win` when Daniel wins and `Loss` otherwise.

| Item | Bound |
|---|---|
| Test cases | 1 to 20 |
| Towers per test | 1 to 1000 |
| Tower length | 1 to 1000 characters |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The input can reach 20 MB, so the program reads it in one pass and keeps per-tower work linear.

The sample input:

```
1
5
BBWWB
BWBB
BB
WWW
WB
```

The sample output:

```
Win
```

## Idea

A tower is a game of its own, and one number decides everything: give each tower a value, add the values, and Daniel wins when the sum is positive. The picture is a ladder of coins, where a black block pushes the value up, a white block pushes it down, and each step after a color change counts half as much as the one before.

Concretely, this is Blue-Red Hackenbush on a bamboo stalk, and every stalk is a surreal number. The value of one tower comes from its leading run of one color and then signed powers of 1/2. The program sums all towers as exact dyadic fractions in a digit array, then normalizes the digits once with carries.

Each block costs `O(1)` array updates, and one test costs `O(max tower length)` for the carry pass. A naive game search tries every move sequence and grows exponentially with the number of blocks.

The takeaway: exact arithmetic on one number per tower replaces a search over game states.

## Why It Works

1. Cutting a block and everything above it is exactly a move in Blue-Red Hackenbush, where black is Left and white is Right.
2. Every stalk is a number, so the sum of towers is a number too, with no fuzzy value.
3. For a number game, Left (Daniel) wins moving first exactly when the total is positive; a total of zero is a second-player win, so Daniel loses it.
4. The value of a stalk follows the sign expansion: a leading run of k blocks of one color is worth k, and the first opposite block turns it into k - 1 + 1/2.
5. Each later block adds or subtracts 1/2^e where e counts its distance from the color change, so one scan per tower yields all terms.
6. Adding the terms per tower into one digit array and resolving carries gives the exact total, compared against zero at the end.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `leadingRun` | length of the first same-color run |
| `exponent` | position of a term after the first color change |
| `valueDigits` | signed coefficient of 2^-e before carrying |
| `carry` | amount moved from digit e to digit e-1 |

The table names the quantities used by the scan and the carry pass.

A script-generated trace of the sample:

```
tower BBWWB  value   11/8
tower BWBB   value    7/8
tower BB     value      2
tower WWW    value     -3
tower WB     value   -1/2
total value 3/4  (0.75)
total > 0 so Daniel wins: Win
```

The total is 3/4, positive, so the sample prints Win.

## Code

**Input scanner.** Two cursors walk the whole input once.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    inc pos
  return value
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It costs one pass over the input bytes.

**Tower value.** The leading run sets the base, then each block adds one signed power of 1/2.

```nim
    var leadingRun = 1
    while leadingRun < towerLength and towerText[leadingRun] == firstColor:
      inc leadingRun
    if leadingRun == towerLength:
      if firstColor == 'B':
        valueDigits[0] += towerLength
      else:
        valueDigits[0] -= towerLength
    else:
      if firstColor == 'B':
        valueDigits[0] += leadingRun - 1
        valueDigits[1] += 1
        for index in leadingRun + 1 .. towerLength - 1:
          let exponent = index - leadingRun + 1
          if towerText[index] == 'B':
            inc valueDigits[exponent]
          else:
            dec valueDigits[exponent]
```

A tower with one color only is worth its length with a sign. Otherwise the exponent grows by one per block, so the loop is linear.

**Carry pass.** One sweep from the top digit down turns the signed coefficients into a canonical binary fraction.

```nim
  for exponent in countdown(maxExponent, 1):
    let coefficient = valueDigits[exponent]
    if coefficient != 0:
      var carry = coefficient div 2
      if coefficient < 0 and coefficient mod 2 != 0:
        dec carry
      valueDigits[exponent] = coefficient - 2 * carry
      valueDigits[exponent - 1] += carry
```

The negative correction makes the carry a floor, so each digit ends in {0, 1}. Without it a negative digit stays negative and the sign is wrong.

**Verdict.** A positive integer digit wins, a zero integer digit needs a nonzero fraction, and everything else loses.

```nim
  var danielWins = false
  if valueDigits[0] > 0:
    danielWins = true
  elif valueDigits[0] == 0:
    for exponent in 1 .. maxExponent:
      if valueDigits[exponent] != 0:
        danielWins = true
        break
```

The answer is appended to a buffer that flushes in blocks, so the tiny output stream costs almost nothing.

## Complexity

Every phase is linear in the bytes it touches.

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Tower scan | `O(total tower characters)` | `O(max tower length)` digits |
| Carry pass | `O(max tower length)` per test | `O(max tower length)` |
| Output | `O(t)` | buffer of the answers |

| Measure | Big O |
|---|---|
| Time | `O(total characters + t * max tower length)` |
| Space | `O(input bytes)` |

A game-tree search is exponential in the number of blocks, so the linear value scan is what makes the maximum input practical.
