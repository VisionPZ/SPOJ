# HABLU — Hablu and Bablu (SPOJ)

<https://www.spoj.com/problems/HABLU/>

## Problem

You receive an integer `H` and a collection `S` of primes or `1`. Count the positive divisors of `H` strictly smaller than `H` that are not multiples of any member in `S`.

Line `1` holds the test case count `t`. Each test case starts with `H` and `K`, the size of `S`.

The next line lists `K` space-separated members of `S`. Print one integer per test case on its own line.

This table lists the bounds from the problem statement and judge page.

| Item | Bound |
|---|---|
| Test cases `t` | `t <= 1500` |
| Number `H` and members of `S` | `<= 10^12` |
| Collection size `K` | `0 <= K <= 500` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `25000 B` |

The `H <= 10^12` bound across `1500` test cases forces sub-linear factorization.

The sample input from the statement:

```
1
58 2
2 3
```

The sample output from the statement:

```
2
```

## Idea

Think of crossing banned prime ingredients off a recipe before counting all ways to combine what remains. Remove every factor matching a prime in `S` from `H`, then count the divisors of the reduced number.

First scan `S` and strip all copies of each prime member from `H`. If `1` appears in `S`, every integer is a multiple of `1`, so print `0`.

Then factor the reduced value with trial division up to `1000` and deterministic Miller-Rabin (a fast primality check). Split remaining composites using Brent's Pollard Rho (a cycle-based factor splitter). Finally subtract `1` when no member of `S` divided `H`, because `H` itself is excluded.

A naive trial loop to `sqrt(H)` scans up to `78498` primes per case and risks timeouts on `1500` large primes or semiprimes. Stripping `S` and splitting large leftovers with Pollard Rho handles every case in a tiny fraction of a second.

## Why It Works

1. Any positive divisor `B` of `H` keeps only prime exponents between `0` and the exponent in `H`.
2. Avoiding multiples of a prime `p` in `S` forces the exponent of `p` in `B` to `0`.
3. A prime in `S` that does not divide `H` never divides any divisor of `H`, so it drops out.
4. Stripping all primes in `S` from `H` leaves `reduced`, whose positive divisors match the valid candidates for `B`.
5. If `1` is in `S`, every integer is divisible by `1`, so the answer is `0`.
6. If `H <= 1`, no positive integer is strictly smaller than `H`, so the answer is `0`.
7. If `reduced < H`, every divisor of `reduced` is strictly smaller than `H`, so the answer is `d(reduced)`.
8. If `reduced == H`, `H` itself is still among the divisors, so the answer is `d(reduced) - 1`.
9. After removing primes up to `1000`, any leftover `<= 10^12` has at most three prime factors because `1009^4 > 10^12`.
10. Deterministic Miller-Rabin with bases `[2, 3, 5, 7, 11, 13, 17]` tests primality exactly far beyond `10^12`.

This table defines the key terms used in the program.

| Term | Meaning |
|---|---|
| `habluCount` | Original integer `H` from the input |
| `reduced` | Value of `H` after dividing out all primes in `S` |
| `hasOne` | Flag set when `1` appears in `S` |
| `smallPrimeCutoff` | Square of `1009`, proving smaller leftovers are prime |
| `d(n)` | Number of positive divisors of `n` |

Each term maps straight to one variable or constant in the code.

A script-traced worked example from `gen.py --trace`:

```
H=58, S=[2, 3]
all_divisors=[1, 2, 29, 58]
proper_divisors=[1, 2, 29]
kept=[1, 29]
reduced=29, d(reduced)=2, answer=2
```

Removing `2` reduces `58` to `29`, and `29 < 58`, so `d(29) = 2` reproduces the sample answer.

## Code

**Exact modular multiplication.** Computes `(leftVal * rightVal) mod modulus` without overflow for values up to `10^12`.

```nim
proc mulMod(leftVal, rightVal, modulus: uint64): uint64 {.inline.} =
  let a = leftVal mod modulus
  let b = rightVal mod modulus
  if a == 0'u64 or b == 0'u64:
    return 0'u64
  if a <= (maxUint64 div b):
    return (a * b) mod modulus
  let approxQuot = uint64(float64(a) * float64(b) / float64(modulus))
  var signedRem = cast[int64](a * b - approxQuot * modulus)
  let signedMod = cast[int64](modulus)
  while signedRem < 0'i64:
    signedRem = signedRem + signedMod
  while signedRem >= signedMod:
    signedRem = signedRem - signedMod
  result = cast[uint64](signedRem)
```

The fast branch runs native `uint64` multiplication whenever it fits in `64` bits. For larger products, `float64` estimates the quotient within `1`, and the two loops fix the signed remainder.

**Divisor counter.** Strips primes up to `1000`, then splits remaining composite factors with an iterative stack and Brent's Pollard Rho.

```nim
proc countDivisors(target: uint64, smallPrimes: seq[uint64]): uint64 =
  var remaining = target
  var divisorCount = 1'u64
  for prime in smallPrimes:
    if prime * prime > remaining:
      break
    if remaining mod prime == 0'u64:
      var exponent = 0'u64
      while remaining mod prime == 0'u64:
        remaining = remaining div prime
        inc exponent
      divisorCount = divisorCount * (exponent + 1'u64)
  if remaining == 1'u64:
    return divisorCount
  if remaining < smallPrimeCutoff or isPrime(remaining):
    return divisorCount * 2'u64
  var stack: array[maxFactorSlots, uint64]
  var factors: array[maxFactorSlots, uint64]
  var stackTop = 1
  var factorCount = 0
  stack[0] = remaining
  while stackTop > 0:
    dec stackTop
    let current = stack[stackTop]
    if current == 1'u64:
      continue
    if current < smallPrimeCutoff or isPrime(current):
      factors[factorCount] = current
      inc factorCount
    else:
      let split = findFactor(current)
      stack[stackTop] = split
      inc stackTop
      stack[stackTop] = current div split
      inc stackTop
  for outer in 1 ..< factorCount:
    let key = factors[outer]
    var inner = outer - 1
    while inner >= 0 and factors[inner] > key:
      factors[inner + 1] = factors[inner]
      dec inner
    factors[inner + 1] = key
  var index = 0
  while index < factorCount:
    let currentPrime = factors[index]
    var runLen = 1'u64
    inc index
    while index < factorCount and factors[index] == currentPrime:
      inc runLen
      inc index
    divisorCount = divisorCount * (runLen + 1'u64)
  result = divisorCount
```

The iterative stack avoids recursion and holds every factor split safely. Sorting and counting equal prime runs handles squares like `p^2` and cubes like `p^3` without special cases.

**Per-case reduction.** Consumes all `K` members of `S`, divides out matching primes, and adjusts for `B < H`.

```nim
    while memberIndex < forbiddenCount:
      let member = nextUint64(inputData, scanPos)
      if not hasOne:
        if member == 1'u64:
          hasOne = true
        elif member > 1'u64 and reduced > 1'u64 and member <= reduced:
          if member > (reduced shr 1):
            if member == reduced:
              reduced = 1'u64
          else:
            while reduced mod member == 0'u64:
              reduced = reduced div member
      inc memberIndex
    if hasOne or habluCount <= 1'u64:
      appendLine(0'u64)
    else:
      let totalDivisors = countDivisors(reduced, smallPrimes)
      let answer = if reduced == habluCount: totalDivisors - 1'u64 else: totalDivisors
      appendLine(answer)
```

Even after `hasOne` turns true or `reduced` hits `1`, the loop finishes reading all `K` integers to keep the scanner aligned. Checking `member > (reduced shr 1)` skips unnecessary division whenever a large prime cannot divide `reduced`.

## Complexity

One pass reads the input, strips `S`, factors `reduced`, and flushes buffered lines.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | Input size (`<= 9.8 MB`) |
| Small-prime sieve | Once up to `1000` (`168` primes) | `O(1)` (`1001` booleans) |
| Stripping `S` | `O(K + log H)` per case | `O(1)` |
| Factoring `reduced` | `O(168 + H^(1/4))` expected | `O(1)` fixed stack |
| Output | One write per `256 KB` block | `256 KB` buffer |

Input scanning and modulo checks dominate total cost at max `t` and `K`.

The overall asymptotic bounds cover all `t` test cases together.

| Measure | Big O |
|---|---|
| Time | `O(total input bytes + t * (K + H^(1/4)))` |
| Space | `O(total input bytes)` |

Full trial division to `sqrt(H)` takes `O(t * sqrt(H) / log H)`, which is far slower on large primes and semiprimes. Pollard Rho keeps factoring near `H^(1/4)` per case while fixed buffers avoid extra allocations.
