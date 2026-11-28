# HANGOVER — Hangover (SPOJ)

<https://www.spoj.com/problems/HANGOVER/>

## Problem

Given a target overhang length `c`, find the smallest number of cards `n` whose harmonic stack reaches at least `c`.

Input contains one target `c` per line with two decimal places, ending at `0.00`. Output prints `n card(s)` on its own line for each test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| target `c` | `0.01 <= c <= 5.20` |
| maximum cards needed | 276 |
| sentinel | `0.00` |
| judge limits | 1 s, 1536 MB |

One tiny precomputed table covers every possible query.

Sample in, sample out:

```
1.00
3.71
0.04
5.19
0.00
```

```
3 card(s)
61 card(s)
1 card(s)
273 card(s)
```

## Idea

Build the card-overhang staircase once and binary search it per query, like checking a printed height chart instead of re-stacking bricks every time.

The algorithm is precomputed harmonic prefix sums plus binary search (halving the search range each step). Each query costs at most nine comparisons.

Summing `1 / (k + 1)` from scratch per case repeats up to 276 divisions on every test line.

## Why It Works

Two facts carry the solution.

1. `n` cards achieve overhang `1/2 + 1/3 + ... + 1/(n + 1)`, which rises strictly with `n` and passes `5.20` at `n = 276`.
2. Over all `n <= 280` and two-decimal targets `c`, every non-exact gap exceeds `1.37e-6`, while exact ties such as `1.45` at `n = 5` stay safe under a `1e-12` rounding margin.

This table names the terms in the binary search check.

| term | meaning |
|---|---|
| `table[mid]` | overhang reached by `mid` cards |
| `overhangTolerance` | `1e-12` margin against float rounding at exact ties |
| `target` | requested overhang `targetCents / 100.0` |

Watch the first few entries of the staircase reach `1.00` at 3 cards.

```
n = 1 -> 1/2           = 0.5000  (< 1.00)
n = 2 -> 1/2 + 1/3     = 0.8333  (< 1.00)
n = 3 -> 5/6 + 1/4     = 1.0833  (>= 1.00 -> answer 3)
```

Parsing each token as integer hundredths (`targetCents`) lets `0.00` act as an exact integer stop condition with no float equality check.

## Code

**Precomputed staircase.** Harmonic sums up to `5.25` are built once before reading queries.

```nim
proc buildOverhangTable(): seq[float] =
  var table: seq[float]
  table.add 0.0
  var harmonic = 0.0
  var cardCount = 1
  while harmonic < maxOverhang:
    harmonic = harmonic + 1.0 / float(cardCount + 1)
    table.add harmonic
    cardCount = cardCount + 1
  return table
```

Stopping at `maxOverhang = 5.25` covers the `5.20` upper bound in 279 entries.

**Hundredths parser.** Ignoring the decimal point turns `3.71` directly into `371`.

```nim
proc nextCents(inputData: string, scanPos: var int, found: var bool): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  if scanPos >= inputData.len:
    found = false
    return 0
  found = true
  var cents = 0
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      cents = cents * 10 + int(ch) - firstDigitValue
    scanPos = scanPos + 1
  return cents
```

Because every input value has two decimal digits, `cents == 0` identifies `0.00` without float parsing overhead.

**Binary search.** Nine halving steps locate the first entry meeting the target.

```nim
proc minCards(targetCents: int, table: seq[float]): int =
  let target = float(targetCents) / centsScale
  var low = 1
  var high = table.high
  while low < high:
    let mid = (low + high) div 2
    if table[mid] + overhangTolerance >= target:
      high = mid
    else:
      low = mid + 1
  return low
```

Adding `overhangTolerance` (`1e-12`) protects exact rational sums such as `0.50` (`n = 1`) and `1.45` (`n = 5`) from binary floating-point truncation.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| table build | 279 additions and divisions | 280 floats |
| input read | one pass over input bytes | input bytes |
| each query | `O(log 280)`, at most 9 steps | constant |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(M + Q log M)` for `M = 280` and `Q` queries |
| space | `O(M + input bytes)` |

Recomputing the harmonic sum from `1` per query takes `O(Q * M)` divisions instead of `O(M)` total divisions.
