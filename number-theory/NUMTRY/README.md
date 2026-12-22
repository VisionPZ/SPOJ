# NUMTRY — Number Theory (SPOJ)

Problem URL: https://www.spoj.com/problems/NUMTRY/

## Problem

For each integer `n`, two functions are defined over its prime factors and divisors.
Compute `f(n) / g(n)` modulo `1000000007` for every test case.

Here `f(n)` is the product of `p^(2e + 1) + 1` over all prime powers `p^e` dividing `n`.
Here `g(n)` is the sum of `n / gcd(n, i)` for `i` from `1` to `n`.

Input starts with `T`, followed by `T` integers `n`, one per line.
Output prints one integer per line: `[f(n) / g(n)] mod 1000000007`.

These constraints bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10000` |
| Query value `n` | `2 <= n <= 10^12` |
| Modulus | `1000000007` |
| Time limit | `0.100s` to `1.192s` (design for `100 ms`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives two small queries.

```text
2
2
4
```

The sample output prints one answer per query.

```text
3
3
```

## Idea

The ratio `f(n) / g(n)` collapses like a canceling fraction into the product of `p + 1` over the distinct prime factors `p` of `n`.
Exponents vanish completely, so the program only splits each `n` into its distinct primes and multiplies `(p + 1)` modulo `1000000007`.

It strips primes up to `97`, reduces exact squares with integer square root, tests primality with deterministic Miller-Rabin, and splits composites with four-slot Brent Pollard-Rho.
Direct summation of `g(n)` takes `O(n)` steps per query and times out far below `10^12`.

The task reduces to fast distinct prime factorization for up to `10000` values at most `10^12`.

## Why It Works

1. Group indices `i` in `1..n` by `k = n / gcd(n, i)`.
   There are exactly `phi(k)` indices giving each divisor `k`, where `phi` is Euler's totient function (count of coprime integers up to `k`).
2. Rewrite `g(n)` as the divisor sum `sum(k * phi(k))` over all divisors `k` of `n`.
   Because `k * phi(k)` is multiplicative, `g(n)` splits across prime powers `p^e` independently.
3. Evaluate `g(p^e)` as a geometric series: `1 + (p - 1) * sum(p^(2j - 1))` for `j = 1..e`.
   That simplifies to `(p^(2e + 1) + 1) / (p + 1)`.
4. Divide `f(p^e)` by `g(p^e)` term by term.
   The numerator `p^(2e + 1) + 1` cancels out, leaving `p + 1` for each prime `p` regardless of `e`.
5. For `n <= 10^12`, Miller-Rabin with bases `{2, 13, 23, 1662803}` is deterministic with zero false primes.
   Strong pseudoprimes and Carmichael numbers below `10^12` are always caught as composite.
6. Reducing exact squares before Pollard-Rho removes `p^2` in one step instead of searching for a cycle of length about `sqrt(p)`.
   Checking `gcd` in batches of `32` steps inside four interleaved Montgomery-arithmetic slots hides multiplication latency across composite queries.

This table maps each formula term to its meaning.

| Term | Meaning |
| --- | --- |
| `k = n / gcd(n, i)` | Divisor contributed by index `i` |
| `phi(k)` | Count of indices `i` with `n / gcd(n, i) = k` |
| `g(p^e)` | Exact value `(p^(2e + 1) + 1) / (p + 1)` |
| `f(n) / g(n)` | Product of `(p + 1)` over distinct primes `p` dividing `n` |

This worked example checks the collapsed formula against the raw definitions.

| `n` | Prime factors | `f(n)` | `g(n)` | `f(n) / g(n)` | `prod(p + 1)` |
| --- | --- | --- | --- | --- | --- |
| `2` | `2^1` | `9` | `3` | `3` | `3` |
| `4` | `2^2` | `33` | `11` | `3` | `3` |
| `12` | `2^2 * 3^1` | `924` | `77` | `12` | `(2 + 1) * (3 + 1) = 12` |
| `561` | `3 * 11 * 17` | `183272544` | `212121` | `864` | `4 * 12 * 18 = 864` |

Every division has remainder zero, and exponents like `2^2` in `4` and `12` leave the answer unchanged.
All products reduce modulo `1000000007` after multiplying `(p + 1) mod 1000000007`, so intermediate values stay below `2^60` inside unsigned 64-bit integers.

## Code

Montgomery multiplication avoids slow 64-bit division inside Miller-Rabin and Pollard-Rho.

```c
static inline u64 montMul(u64 leftVal, u64 rightVal, u64 modulus, u64 inverse) {
  u128 product = (u128)leftVal * rightVal;
  u64 reduced = (u64)product * inverse;
  u64 highWord = (u64)((product + (u128)reduced * modulus) >> 64);
  return highWord >= modulus ? highWord - modulus : highWord;
}
```

The `inverse` satisfies `modulus * inverse ≡ -1 (mod 2^64)` for odd `modulus`.
Adding `reduced * modulus` clears the low 64 bits so shifting right divides by `2^64` in one pass.
One conditional subtract keeps the result in `[0, modulus - 1]` in constant time.

Deterministic Miller-Rabin classifies every odd candidate up to `10^12` with four bases.

```c
  u64 inverse = montInv(candidate);
  u64 montOne = (u64)(0ULL - candidate) % candidate;
  u64 montMinusOne = candidate - montOne;
  u64 montRadixSq = (u64)(((u128)montOne * montOne) % candidate);
  static const u64 bases[4] = {2ULL, 13ULL, 23ULL, 1662803ULL};
```

Each base is reduced modulo `candidate` and skipped when zero so primes matching a base pass.
No composite below `1122004669633` survives all four bases, covering the full `n <= 10^12` range.
Total work per prime candidate is at most `4 * log2(n)` Montgomery squarings.

Four-slot refilling Brent Pollard-Rho keeps four independent composites moving without lockstep waiting.

```c
static void brentRefillFour(void *valuesPtr, void *factorsPtr, int count) {
  u64 *values = (u64 *)valuesPtr;
  u64 *factors = (u64 *)factorsPtr;
  RhoSlot slots[4];
  int nextEntry = 0;
  int activeCount = 0;
  for (int lane = 0; lane < 4 && nextEntry < count; ++lane) {
    resetSlot(&slots[lane], values[nextEntry], nextEntry);
    ++nextEntry;
    ++activeCount;
  }
```

Whenever a lane finds a factor, it immediately refills with `values[nextEntry]` while the other three lanes continue.
If a batched `gcd` equals `modulus`, `brentSingle` replays with a fresh polynomial offset and falls back to odd trial division if needed.
Any trailing active lanes finish through `brentSingle` with bounded step counts.

Exact square reduction eliminates prime squares before Pollard-Rho runs.

```nim
proc exactSqrt(value: uint64): uint64 {.inline.} =
  var root = uint64(sqrt(float64(value)))
  while (root + 1'u64) * (root + 1'u64) <= value:
    inc(root)
  while root * root > value:
    dec(root)
  return root
```

Because `value <= 10^12 < 2^53`, `float64(value)` is exact and the loops correct any rounding by one.
Calling `reduceSquare` repeatedly removes `p^2`, `p^4`, and higher even powers before primality or Rho checks.
If `remaining` drops below `10201` (`101^2`), it is prime because all factors below `101` were already divided out.

Multi-factor composites use a fixed iterative stack and duplicate filtering.

```nim
  result = 1'u64
  for idx in 0 ..< primeCount:
    let primeVal = primes[idx]
    var duplicate = false
    for prevIdx in 0 ..< idx:
      if primes[prevIdx] == primeVal:
        duplicate = true
        break
    if not duplicate:
      result = (result * ((primeVal + 1'u64) mod answerMod)) mod answerMod
```

A value at most `10^12` has at most `11` distinct prime factors, so the 32-element arrays never overflow.
Deduplicating ensures a prime appearing as both `p` and `p * q` multiplies `(p + 1)` exactly once.
Taking `mod answerMod` before multiplying keeps every intermediate product under `10^18`.

The main loop strips small primes, queues hard composites, splits them in batches, and buffers output.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< testCount:
    outputBuffer.add($answers[caseIdx])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Input is read once into `inputData` and scanned by `nextUInt64`, which skips whitespace, blank lines, and carriage returns.
Output flushes only every `262144` bytes and once at the end, avoiding per-line stream overhead.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and integer scan | `O(L)` for `L` input bytes | `O(L + T)` |
| Small-prime division (`2..97`) | `O(T)` | `O(1)` |
| Deterministic Miller-Rabin | `O(T log n)` | `O(1)` |
| Four-slot Brent Pollard-Rho | `O(T * n^(1/4))` expected | `O(T)` |
| Buffered output write | `O(T)` | `O(1)` fixed block |
| Total | `O(L + T * n^(1/4))` expected | `O(L + T)` |

Here `n <= 10^12` puts `n^(1/4)` near `1000`, so every query finishes in microseconds rather than milliseconds.
The naive divisor sum takes `O(T * n)` steps, which is around `10^16` operations at maximum bounds.

Algebraic cancellation removes the sum, and four-slot Montgomery Pollard-Rho keeps the worst-case factorization well inside the limit.
