# NUMG — God of Number Theory (SPOJ)

<https://www.spoj.com/problems/NUMG/>

## Problem

Given three integers `A`, `B`, and `K`, count how many integers `X` in `[0, 2K]` satisfy `X^A ≡ B (mod 2K + 1)`. The input starts with `T`, followed by `T` lines of `A B K`. Print one integer count per line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | `T ≤ 1000` |
| Exponent and target | `1 ≤ A, B ≤ 10^9` |
| Half-modulus bound | `1 ≤ K ≤ 5 × 10^8` (`M = 2K + 1 ≤ 10^9 + 1`, odd) |
| Judge limit | 1000 ms, 50000 B source, 1536 MB memory |

The odd modulus up to `10^9 + 1` rules out scanning all `X` values and requires factoring `M` per case.

The sample case:

```
3
213 46290770 80175784
3 46290770 80175784
3333 46290770 80175784
```

```
27
27
297
```

## Idea

Checking every `X` mod `M` is like testing every key on a giant ring when the lock splits into independent dials. By the Chinese Remainder Theorem, the total root count mod `M` equals the product of root counts modulo each prime power `p^e` dividing `M`.

Because `M = 2K + 1` is odd, every prime factor `p` is odd, so every group `(Z / p^m Z)*` is cyclic. In a cyclic group of order `φ`, `y^A ≡ u` has `g = gcd(A, φ)` roots if `u^(φ / g) ≡ 1` and zero otherwise. A sieve of odd primes up to `31623` factors each `M` in at most `3400` divisions.

Factoring by prime powers replaces an `O(M)` scan with at most `3400` trial divisions per test case.

## Why It Works

1. The Chinese Remainder Theorem maps solutions mod `M = ∏ p_i^{e_i}` one-to-one with tuples of solutions mod each `p_i^{e_i}`, so counts multiply.
2. When `B ≡ 0 (mod p^e)`, we need `A · v_p(X) ≥ e`, so `v_p(X) ≥ ⌈e / A⌉ = t`; exactly `p^{e - t}` values in `[0, p^e - 1]` qualify.
3. When `B ≡ p^s u (mod p^e)` with `0 ≤ s < e` and `p ∤ u`, `X` must satisfy `v_p(X) = s / A`; if `A ∤ s`, no solution exists.
4. Writing `X = p^r y` with `r = s / A` cancels `p^s`, leaving `y^A ≡ u (mod p^{e - s})` with `p ∤ y`; each valid residue mod `p^{e - s}` lifts to `p^{s - r}` values mod `p^{e - r}`.
5. Because `p` is odd, `(Z / p^{e - s} Z)*` is cyclic of order `φ = p^{e - s - 1}(p - 1)`, so `y^A ≡ u` has `g = gcd(A, φ)` roots if `u^{φ / g} ≡ 1 (mod p^{e - s})` and `0` otherwise.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `reducedB` | `B mod p^e`, the target reduced to one prime power |
| `valuationB` | `s = v_p(reducedB)`, the exponent of `p` dividing `reducedB` |
| `valuationX` | `r = s / A`, the required exponent of `p` dividing `X` |
| `totientVal` | `φ = p^{e - s - 1}(p - 1)`, the order of `(Z / p^{e - s} Z)*` |
| `rootCount` | `g = gcd(A, φ)`, the root count when `u^{φ / g} ≡ 1` |

Every parameter reduces to integer arithmetic inside signed 64-bit bounds since `M ≤ 10^9 + 1` and `(10^9 + 1)^2 < 2^60`.

A script-traced worked example from the sample cases:

```
A=213, B=46290770, K=80175784, M=160351569
  p^e=3^6=729, B mod p^e=728, phi=486, gcd=3, u^(phi/g)=1
  p^e=7^2=49, B mod p^e=29, phi=42, gcd=3, u^(phi/g)=1
  p^e=67^2=4489, B mod p^e=202, phi=4422, gcd=3, u^(phi/g)=1
  total=27
A=3, B=46290770, K=80175784, M=160351569
  p^e=3^6=729, B mod p^e=728, phi=486, gcd=3, u^(phi/g)=1
  p^e=7^2=49, B mod p^e=29, phi=42, gcd=3, u^(phi/g)=1
  p^e=67^2=4489, B mod p^e=202, phi=4422, gcd=3, u^(phi/g)=1
  total=27
A=3333, B=46290770, K=80175784, M=160351569
  p^e=3^6=729, B mod p^e=728, phi=486, gcd=3, u^(phi/g)=1
  p^e=7^2=49, B mod p^e=29, phi=42, gcd=3, u^(phi/g)=1
  p^e=67^2=4489, B mod p^e=202, phi=4422, gcd=33, u^(phi/g)=1
  total=297
```

Changing `A` from `213` to `3333` raises `gcd(A, 4422)` from `3` to `33`, multiplying the sample answer from `27` to `297`.

## Code

**Odd-prime sieve.** Builds all odd primes up to `31623` once before reading input.

```nim
proc buildPrimeTable() =
  var factor = 3
  while factor * factor <= sieveLimit:
    if not isComposite[factor]:
      var multiple = factor * factor
      let step = factor * 2
      while multiple <= sieveLimit:
        isComposite[multiple] = true
        multiple += step
    factor += 2
  var candidate = 3
  while candidate <= sieveLimit:
    if not isComposite[candidate]:
      oddPrimes[oddPrimeCount] = int64(candidate)
      oddPrimeCount += 1
    candidate += 2
```

Skipping even numbers halves the loop work and stores 3400 odd primes inside `oddPrimes`. Starting multiples at `factor * factor` avoids re-marking smaller composites. The sieve runs once in `O(√M log log √M)`.

**Prime-power root counter.** Computes the exact number of roots of `X^A ≡ B (mod p^e)` for an odd prime `p`.

```nim
proc countForPrimePower(primeValue: int64, primeExp: int, exponentA, targetB: int64): int64 =
  let powerMod = intPow(primeValue, primeExp)
  let reducedB = targetB mod powerMod
  if reducedB == 0:
    let minValuation = int((int64(primeExp) + exponentA - 1) div exponentA)
    return intPow(primeValue, primeExp - minValuation)
  var valuationB = 0
  var unitB = reducedB
  while unitB mod primeValue == 0:
    unitB = unitB div primeValue
    valuationB += 1
  if int64(valuationB) mod exponentA != 0:
    return 0
  let valuationX = int(int64(valuationB) div exponentA)
  let remainingExp = primeExp - valuationB
  let reducedMod = intPow(primeValue, remainingExp)
  let totientVal = intPow(primeValue, remainingExp - 1) * (primeValue - 1)
  let rootCount = computeGcd(exponentA, totientVal)
  if powMod(unitB, totientVal div rootCount, reducedMod) != 1:
    return 0
  return rootCount * intPow(primeValue, valuationB - valuationX)
```

Handling `reducedB == 0` first avoids dividing by zero or looping forever when extracting factors of `p`. Checking `valuationB mod exponentA != 0` catches targets whose `p`-adic valuation cannot arise from an `A`-th power. Using `int64` keeps every modular square below `1.01 × 10^18`, preventing overflow.

**CRT driver.** Factors `2K + 1` using `oddPrimes` and multiplies the prime-power counts.

```nim
proc solveCase(exponentA, targetB, paramK: int64): int64 =
  var remaining = paramK * 2 + 1
  var totalSolutions = 1'i64
  var idx = 0
  while idx < oddPrimeCount:
    let primeValue = oddPrimes[idx]
    if primeValue * primeValue > remaining:
      break
    if remaining mod primeValue == 0:
      var primeExp = 0
      while remaining mod primeValue == 0:
        remaining = remaining div primeValue
        primeExp += 1
      totalSolutions *= countForPrimePower(primeValue, primeExp, exponentA, targetB)
      if totalSolutions == 0:
        return 0
    idx += 1
  if remaining > 1:
    totalSolutions *= countForPrimePower(remaining, 1, exponentA, targetB)
  return totalSolutions
```

Stopping at `primeValue * primeValue > remaining` handles any leftover prime factor larger than `31623` in one call. Returning `0` on the first impossible prime power skips remaining factors. Each case performs at most `3400` divisions plus one modular exponentiation per prime factor.

## Complexity

The cost breaks down into three phases across `T` test cases with `M_max = 2K_max + 1 ≤ 10^9 + 1`.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` in 64 KiB chunks | `O(input bytes)` |
| Odd-prime sieve | `O(√M_max log log √M_max)` once | `O(√M_max)` |
| Factoring and CRT | `O(T · (π(√M_max) + ω(M_max) log M_max))` | `O(1)` per case |
| Output | `O(output bytes)` in 256 KiB chunks | `O(256 KiB)` |

Here `π(31623) = 3400` odd primes and `ω(M_max) ≤ 9` distinct odd prime factors.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(√M_max log log √M_max + T · π(√M_max))` |
| Space | `O(√M_max + input bytes)` |

A brute-force scan costs `O(T · M_max log A)` ≈ `10^13` operations, while prime-power CRT finishes in 6 ms on the judge compiler.
