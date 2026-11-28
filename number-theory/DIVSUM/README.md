# DIVSUM — Divisor Summation (SPOJ)

<https://www.spoj.com/problems/DIVSUM/>

## Problem

Given a positive integer `n`, print the sum of all its proper divisors (positive divisors strictly less than `n`).

Input starts with test count `t`, followed by `t` integers `n`. Output prints one proper divisor sum per line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `t` | up to `200 000` |
| query value `n` | `1 <= n <= 500 000` |
| proper divisor sum of `1` | `0` |
| judge limits | 3 s, 1536 MB |

One precomputed sieve table turns all `200 000` queries into instant lookups.

Sample in, sample out:

```
3
2
10
20
```

```
1
8
22
```

## Idea

Stamp each divisor onto all of its multiples up to `500 000` once, like dropping a ticket on every second seat, then every third seat, and reading the pile at each seat later.

The algorithm is a multiple-stamping divisor sieve plus `O(1)` lookup per query, paired with bulk input scanning and 128 KiB block output. Building the table takes about `6.2 * 10^6` additions total.

Factoring each query by trial division up to square root of `n` performs up to `707` divisions per case across `200 000` cases.

## Why It Works

Two facts carry the sieve.

1. Any proper divisor `d` of `m` satisfies `d <= m / 2`, so divisors above `250 000` never appear as proper divisors inside `1 .. 500 000`.
2. Starting each divisor `d` at `2 * d` excludes `d` itself from `sums[d]`, so `sums[m]` accumulates only divisors strictly below `m`.

This table lists the sieve terms.

| term | meaning |
|---|---|
| `maxQueryValue` | table ceiling `500 000` |
| `divisor` | candidate proper divisor from `1` to `250 000` |
| `multiple` | multiples `2 * divisor, 3 * divisor, ...` at most `500 000` |

Trace `sums[1 .. 6]` as divisors `1, 2, 3` stamp their multiples:

```
init    : [0, 0, 0, 0, 0, 0, 0]
d = 1   : [0, 0, 1, 1, 1, 1, 1]
d = 2   : [0, 0, 1, 1, 3, 1, 3]
d = 3   : [0, 0, 1, 1, 3, 1, 6]
result  : sums[1]=0, sums[2]=1, sums[4]=3, sums[6]=6
```

`sums[1]` stays `0` because `2 * 1` starts at `2`, matching the rule that `1` has no proper divisors.

## Code

**Precomputed table.** One pass builds every proper divisor sum before reading test cases.

```nim
proc buildDivisorSums(): seq[int] =
  var sums = repeat(0, maxQueryValue + 1)
  for divisor in 1 .. maxQueryValue div 2:
    var multiple = divisor + divisor
    while multiple <= maxQueryValue:
      sums[multiple] = sums[multiple] + divisor
      multiple = multiple + divisor
  return sums
```

Starting `multiple` at `divisor + divisor` skips `divisor` itself and visits `500000 * H(250000)` slots, about `6.2 * 10^6` additions.

**Query loop.** Each query indexes `properSums` once and buffers lines in 128 KiB blocks.

```nim
let properSums = buildDivisorSums()
var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for _ in 1 .. caseCount:
  let queryVal = nextInt(inputData, scanPos)
  outputBuffer.add $properSums[queryVal]
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Scanning digits by index avoids allocating `200 000` token strings, and block flushing bounds output memory at 128 KiB.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| table sieve | `O(M log M)` for `M = 500 000` | `500 001` ints |
| input read | one pass over input bytes | input bytes |
| `t` queries | `O(t)` table lookups | constant |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(M log M + t)` for `M = 500 000` and `t` queries |
| space | `O(M + input bytes)` |

Trial division per query costs `O(t * sqrt(M))` divisions, roughly 20 times more operations at `t = 200 000` with costly modulo checks.
