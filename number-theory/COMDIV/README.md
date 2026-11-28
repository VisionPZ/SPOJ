# COMDIV — Number of Common Divisors (SPOJ)

<https://www.spoj.com/problems/COMDIV/>

## Problem

Given `T` pairs of positive integers `(A, B)`, count how many positive integers divide both `A` and `B`.

Input starts with `T`, followed by `T` lines each containing `A` and `B`. Output prints one integer divisor count per pair.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `T` | `<= 1 000 000` |
| pair values `A`, `B` | `1 <= A, B <= 1 000 000` |
| judge limits | 0.6 s, 1536 MB |

One precomputed divisor-count sieve plus 1 MiB chunked IO clears one million pairs within 600 ms.

Sample in, sample out:

```
3
100000 100000
12 24
747794 238336
```

```
36
6
2
```

## Idea

Take the greatest common divisor of each pair and look up its divisor count in a pre-stamped table, like checking one shared ticket index instead of factoring two numbers every time.

The algorithm is Euclid's greatest common divisor (`gcd`) plus a multiple-stamping divisor sieve over streaming 1 MiB input chunks. Every pair costs one fast `gcd` and one array read.

Counting divisors by trial division up to square root of `gcd` performs up to `1000` divisions on each of `1 000 000` pairs.

## Why It Works

Two facts carry the solution.

1. An integer `d` divides both `A` and `B` if and only if `d` divides `gcd(A, B)`.
2. Precomputing `divisorCounts[x]` for `1 <= x <= 1 000 000` once turns every post-`gcd` count into a single array lookup.

This table lists the components of the pipeline.

| step | role |
|---|---|
| `buildDivisorCounts` | increments every multiple of each divisor `2 .. 1 000 000` once |
| `gcd` | shrinks `(A, B)` to their greatest common divisor in `O(log min(A, B))` |
| `readBuffer` loop | streams up to 20 MB of input through one 1 MiB chunk |

Trace the second sample pair `(12, 24)`:

```
gcd(12, 24) = 12
divisorCounts[12] = 6  (divisors: 1, 2, 3, 4, 6, 12)
```

Initializing `counts` with `1` accounts for divisor `1` everywhere in one allocation, so the sieve starts at `divisor = 2`.

## Code

**Divisor table.** One pass stamps every divisor `2 .. 1 000 000` onto its multiples.

```nim
proc buildDivisorCounts(): seq[int] =
  var counts = repeat(1, maxLimit + 1)
  for divisor in 2 .. maxLimit:
    var multiple = divisor
    while multiple <= maxLimit:
      counts[multiple] = counts[multiple] + 1
      multiple = multiple + divisor
  return counts
```

This loop executes about `13.4 * 10^6` integer increments once at startup.

**Streaming parser and output.** Reading 1 MiB chunks avoids storing 20 MB of text lines before processing.

```nim
while true:
  let bytesRead = stdin.readBuffer(addr chunk[0], chunkSize)
  if bytesRead == 0:
    break
  for idx in 0 ..< bytesRead:
    let ch = chunk[idx]
    if ch >= '0' and ch <= '9':
      currentVal = currentVal * 10 + int(ch) - firstDigitValue
      inToken = true
    elif inToken:
      if not hasCount:
        remainingPairs = currentVal
        hasCount = true
      elif not hasFirst:
        firstVal = currentVal
        hasFirst = true
      else:
        if remainingPairs > 0:
          let common = gcd(firstVal, currentVal)
          outputBuffer.add $divisorCounts[common]
          outputBuffer.add "\n"
          remainingPairs = remainingPairs - 1
          if outputBuffer.len >= flushBlockBytes:
            stdout.write outputBuffer
            outputBuffer.setLen 0
        hasFirst = false
      currentVal = 0
      inToken = false
```

Buffered 128 KiB writes keep syscalls minimal across one million output lines.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| table sieve | `O(M log M)` for `M = 1 000 000` | `1 000 001` ints |
| chunked read | one `readBuffer` per 1 MiB | `1 MiB` chunk |
| `T` pairs | `O(T log M)` `gcd` steps | constant |
| output write | one write per 128 KiB block | `128 KiB` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(M log M + T log M)` |
| space | `O(M)` |

Factoring `gcd(A, B)` by trial division per pair costs `O(T * sqrt(M))` divisions and misses the 600 ms judge limit at `T = 1 000 000`.
