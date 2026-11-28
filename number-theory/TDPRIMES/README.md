# TDPRIMES — Printing Some Primes (SPOJ)

<https://www.spoj.com/problems/TDPRIMES/>

## Problem

List all prime numbers strictly below `100 000 000`, printing only the 1st, 101st, 201st, and every subsequent 100th prime.

There is no input. Output prints one sampled prime per line.

This table lists the bounds and judge limits.

| item | bound |
|---|---|
| upper limit | `< 10^8` |
| total primes below `10^8` | `5 761 455` |
| emitted lines (`index mod 100 == 1`) | `57 615` |
| judge limits | 1.325 s, 1536 MB |

One L1-sized segmented odd-only sieve finishes well under the time gate.

Sample out (first three and last three lines):

```
2
547
1229
...
99995257
99996931
99998953
```

## Idea

Slide a 32 KiB window across only odd numbers instead of storing all `10^8` integers at once, like stamping a short stencil down a long hallway so the stencil never leaves your hand.

The algorithm is an odd-only segmented sieve of Eratosthenes with a 128 KiB output buffer. Keeping only `32 768` odd flags in memory keeps the working table inside the CPU L1 cache.

A single `100 MB` array suffers cache misses on every prime mark, and trial division per number times out past `10^7`.

## Why It Works

Two facts keep the sieve minimal and fast.

1. Every composite below `10^8` has an odd prime factor at most `9999` (except even numbers, which are skipped altogether).
2. A segment of `32 768` odd numbers spans `65 536` integers, so base primes advance by `basePrime` slots instead of `2 * basePrime`.

This table lists the key sieve variables.

| term | meaning |
|---|---|
| `basePrimes` | the 1228 odd primes from `3` to `9973` |
| `segLow` | smallest odd integer in the current window |
| `firstOdd` | smallest odd multiple of `basePrime` at least `max(basePrime^2, segLow)` |
| `nextEmitCount` | next prime index matching `1 mod 100`, removing modulo division from the scan |

Trace how the first segment starting at `segLow = 3` marks multiples of `3`:

```
index:   0   1   2   3   4   5   6   7
value:   3   5   7   9  11  13  15  17
marks:   .   .   .   x   .   .   x   .
```

Starting `firstOdd` at `max(basePrime^2, ceil(segLow / basePrime) * basePrime)` and adding `basePrime` when even keeps every prime itself unmarked.

## Code

**Odd base primes.** One small pass collects odd primes up to `9999`.

```nim
proc buildOddBasePrimes(): seq[int] =
  var composite = repeat(false, rootLimit + 1)
  var primes: seq[int]
  var candidate = 3
  while candidate <= rootLimit:
    if not composite[candidate]:
      primes.add candidate
      var multiple = candidate * candidate
      while multiple <= rootLimit:
        composite[multiple] = true
        multiple = multiple + candidate * 2
    candidate = candidate + 2
  return primes
```

Stepping `multiple` by `candidate * 2` skips even multiples during setup.

**Segmented sweep.** Each 32 KiB segment clears in cache, marks odd multiples, and emits every 100th prime.

```nim
while segLow <= maxLimit:
  var segHigh = segLow + (segmentOdds - 1) * 2
  if segHigh > maxLimit:
    segHigh = maxLimit
  let segLen = (segHigh - segLow) div 2 + 1
  for idx in 0 ..< segLen:
    marked[idx] = false
  for basePrime in basePrimes:
    let sq = basePrime * basePrime
    if sq > segHigh:
      break
    var firstOdd = ((segLow + basePrime - 1) div basePrime) * basePrime
    if firstOdd < sq:
      firstOdd = sq
    if (firstOdd and 1) == 0:
      firstOdd = firstOdd + basePrime
    var markIdx = (firstOdd - segLow) shr 1
    while markIdx < segLen:
      marked[markIdx] = true
      markIdx = markIdx + basePrime
```

Tracking `nextEmitCount` avoids running `primeCount mod 100` on all `5.76 * 10^6` primes.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| base primes | `O(sqrt(N) log log sqrt(N))` | `10 000` bools and `1228` ints |
| segmented sieve | `O(N log log N)` cache-local writes | `32 768` bools (`32 KB`) |
| output write | one write per 128 KiB block | `128 KiB` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(N log log N)` for `N = 10^8` |
| space | `O(sqrt(N) + segmentOdds)` |

An unsegmented `10^8`-byte sieve uses `O(N)` RAM and stalls on cache misses, whereas a 32 KiB window stays inside L1 cache.
