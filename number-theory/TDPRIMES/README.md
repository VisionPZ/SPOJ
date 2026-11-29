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

One bit-packed, presieved 32 KiB segmented odd sieve finishes well under the time gate.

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

Slide a 32 KiB bitset window across odd numbers and pre-stamp the smallest prime rhythms once, like rolling an inked wallpaper pattern down a hallway before dotting only the rarer marks.

The algorithm is a bit-packed odd-only segmented sieve of Eratosthenes with a `3 * 5 * 7 * 11 * 13` presieve tile and 64-bit word popcounts. Each `uint64` word packs 64 odd numbers, so most words skip 64 candidates in one popcount without testing individual bits.

A flat byte-per-integer sieve stalls on cache misses and branch mispredictions across fifty million odd candidates.

Takeaway: pack 64 odd flags per word, copy small-prime composites from a repeating tile, and count whole words at once.

## Why It Works

Three facts keep the sieve compact and fast.

1. The `50 000 000` odd integers below `10^8` fit into `totalWords = 781 250` exact 64-bit words (`781 250 * 64 = 50 000 000`), where global bit `k` represents `2 * k + 1`.
2. Because `64` is coprime to `3 * 5 * 7 * 11 * 13 = 15 015`, the composite mask of those five primes repeats every `patternWords = 15 015` words (`120 KB`), eliminating forty percent of all sieve writes via `copyMem`.
3. A 64-bit word holds at most 64 primes while `sampleStep = 100`, so at most one sampled prime can fall inside any word.

This table lists the key sieve variables.

| term | meaning |
|---|---|
| `presievePattern` | repeating `15 015`-word bitmask of odd multiples of `3, 5, 7, 11, 13` |
| `compositeBits` | `4096`-word (`32 KiB`) L1-resident window covering `262 144` odd numbers |
| `nextOddIdx` | rolling segment-local offset for each odd base prime `>= 17`, avoiding division per segment |
| `emitCountdown` | remaining primes before the next printed line, updated whole words at a time |

Trace the first eight odd slots (`k = 0 .. 7`, values `1 .. 15`) in word `0` after presieving and applying `wordZeroPrimeMask`:

```
k:       0   1   2   3   4   5   6   7
value:   1   3   5   7   9  11  13  15
bit:     1   0   0   0   1   0   0   1   (0 = prime, 1 = composite)
```

Fixing word `0` marks `1` composite and restores `3, 5, 7, 11, 13` as prime while preserving composite `9` and `15`.

## Code

**Presieve tile and base primes.** Startup builds the repeating `15 015`-word mask for `3 .. 13` and collects odd primes `17 .. 9973`.

```nim
proc initPresieveAndBasePrimes() =
  const smallPrimes = [3, 5, 7, 11, 13]
  const patternBits = patternWords shl 6
  for smallPrime in smallPrimes:
    var oddIdx = smallPrime shr 1
    while oddIdx < patternBits:
      presievePattern[oddIdx shr 6] =
        presievePattern[oddIdx shr 6] or (1'u64 shl (oddIdx and 63))
      oddIdx += smallPrime

  var rootComposite: array[rootLimit + 1, bool]
  var candidate = 3
  while candidate <= rootLimit:
    if not rootComposite[candidate]:
      if candidate >= 17:
        sievePrimes[primeTotal] = int32(candidate)
        squareOddIdx[primeTotal] = int32((candidate * candidate) shr 1)
        primeTotal += 1
      var multiple = candidate * candidate
      while multiple <= rootLimit:
        rootComposite[multiple] = true
        multiple += candidate shl 1
    candidate += 2
```

Storing `squareOddIdx` lets each base prime enter the active set at its square without per-segment division.

**Unrolled segment marking.** Active primes `>= 17` stamp four odd multiples per loop iteration inside the 32 KiB `compositeBits` window.

```nim
  for i in 0 ..< activeCount:
    let step = int(sievePrimes[i])
    var markIdx = int(nextOddIdx[i])
    let unrollLimit = segBits - step * 3
    while markIdx < unrollLimit:
      let m1 = markIdx + step
      let m2 = markIdx + step * 2
      let m3 = markIdx + step * 3
      compositeBits[markIdx shr 6] = compositeBits[markIdx shr 6] or (1'u64 shl (markIdx and 63))
      compositeBits[m1 shr 6] = compositeBits[m1 shr 6] or (1'u64 shl (m1 and 63))
      compositeBits[m2 shr 6] = compositeBits[m2 shr 6] or (1'u64 shl (m2 and 63))
      compositeBits[m3 shr 6] = compositeBits[m3 shr 6] or (1'u64 shl (m3 and 63))
      markIdx += step * 4
    while markIdx < segBits:
      compositeBits[markIdx shr 6] = compositeBits[markIdx shr 6] or (1'u64 shl (markIdx and 63))
      markIdx += step
    nextOddIdx[i] = int32(markIdx - segBits)
```

Subtracting `segBits` carries the exact phase of every prime directly into the next segment.

**Word-level prime counting.** Inverting `compositeBits[w]` exposes 64 odd prime flags at once for `popcount64`.

```nim
  for w in 0 ..< segWords:
    var primeBits = not compositeBits[w]
    let wordPrimeCount = popcount64(primeBits)
    if wordPrimeCount < emitCountdown:
      emitCountdown -= wordPrimeCount
    else:
      var skip = emitCountdown - 1
      while skip > 0:
        primeBits = primeBits and (primeBits - 1'u64)
        skip -= 1
      let bitPos = int(countTrailingZeros64(primeBits))
      let primeVal = ((globalOddBase + (w shl 6) + bitPos) shl 1) or 1
      appendPrime(primeVal)
      primeBits = primeBits and (primeBits - 1'u64)
      emitCountdown = sampleStep - popcount64(primeBits)
```

Over ninety percent of words take the fast subtraction branch and never inspect individual prime bits.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| presieve and base primes | `O(patternWords + sqrt(N) log log sqrt(N))` | `120 KB` tile + `15 KB` tables |
| segmented bit sieve | `O(N log log N)` cache-local bit ops | `32 KiB` (`4096` `uint64` words) |
| word popcount scan | `O(N / 128)` word popcounts | constant |
| output write | one `writeBuffer` per 128 KiB block | `128 KiB` buffer |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(N log log N)` for `N = 10^8` |
| space | `O(sqrt(N) + patternWords + segmentWords)` |

An unsegmented byte array touches `100 MB` of memory and branches on every candidate, whereas a presieved 32 KiB bitset stays inside CPU cache.
