# TIP3 — Totient in permutation (hard) (SPOJ)

https://www.spoj.com/problems/TIP3/

## Problem

Given one integer `M`, find the greatest integer `N` strictly between `1` and `M` such that `phi(N)` is a digit permutation of `N` and `N / phi(N)` is minimal. Here `phi(N)` counts the integers from `1` to `N` that share no factor above `1` with `N`.

Print `N` on a single line without leading zeros. Print `No solution.` if no valid `N` exists below `M`.

The table summarizes input limits and judge constraints.

| Item | Value |
| :--- | :--- |
| Input | One integer `M` with `1 < M < 10^27` |
| Output | Greatest optimal `N`, or `No solution.` |
| Time limit | 20 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Values of `M` can reach 27 digits, so comparisons need wider integer arithmetic than 64 bits.

Sample inputs and outputs:

Input:
```
22
```
Output:
```
21
```

Input:
```
222
```
Output:
```
63
```

Input:
```
2222
```
Output:
```
291
```

## Idea

Think of balancing a beam around `sqrt(M)` where two prime factors sit at equal distance `t` from a midpoint `u`. For `M` above `10^6`, the winning `N` is a semiprime `N = p * q` with `p = u - t` and `q = u + t`.

That midpoint fixes the difference `D = N - phi(N) = 2u - 1` and forces `u = 5 (mod 9)` and `t = 0 (mod 3)`. Stepping `u` outward from `sqrt(M - 1)` in exact ratio-bound order finds the global minimum after a few bands, while checking digit histograms with a small-prime sieve over `t` cuts almost all candidates.

A naive scan of all integers below `M` is impossible when `M` approaches `10^27`. Exact small-table search handles `M <= 10^6` and catches non-semiprime ties such as `63 = 3^2 * 7` and `2817 = 3^2 * 313`.

## Why It Works

1. A digit permutation preserves the digit sum modulo `9`, so `9` divides `N - phi(N)`. A single prime has `N - phi(N) = 1`, and a prime square `p^2` has `N - phi(N) = p`; neither is divisible by `9`.
2. Any candidate `N` with `N / phi(N) <= B` forces every prime factor `p` to satisfy `p >= ceil(N_best / D_best)`. Near `10^27`, a semiprime near `sqrt(M)` pushes that floor above `10^13`, so no product of three or more primes fits below `M`.
3. Writing `N = p * q` with `p = u - t` and `q = u + t` gives `N = u^2 - t^2` and `D = 2u - 1`. Minimizing `N / (N - D)` is equivalent to minimizing `D / N` by exact 192-bit cross-multiplication `D1 * N2 <= D2 * N1`.
4. Since `9 | (2u - 1)`, we get `u = 5 (mod 9)` and `u = 2 (mod 3)`. For both `u - t` and `u + t` to avoid factor `3`, `t` must be a multiple of `3`; parity forces `t` and `u` to differ mod `2`, so `t` advances in steps of `6`.
5. For `u <= sqrt(M - 1)`, the smallest possible ratio at `u` is `(2u - 1) / u^2`. For `u > sqrt(M - 1)`, the smallest possible ratio is `(2u - 1) / (M - 1)`, and `t` starts at `ceil(sqrt(u^2 - (M - 1)))`.
6. Expanding active `u` bands in order of these lower bounds stops as soon as the next band cannot beat or tie the best ratio found. Ties keep the larger `N`.
7. Splitting `N` and `phi(N)` at `10^15` keeps both low halves under `10^15` and tracks each digit count in a 5-bit lane inside one `uint64`. Because `N` has at most 27 digits, no lane exceeds `31`.

The table defines the notation used in the derivation and code.

| Term | Meaning |
| :--- | :--- |
| `u` | Midpoint `(p + q) / 2` with `u = 5 (mod 9)` |
| `t` | Half-gap `(q - p) / 2` stepping by `6` |
| `D` | Totient difference `N - phi(N) = 2u - 1` |
| `BaseLo` | Split radix `10^15` separating high and low parts |
| `hist1000` | Packed 5-bit-per-digit counts for `000..999` |

Every variable in the program maps directly to one row in this table.

Worked example for `M = 10^10`:

- `root = floor(sqrt(10^10 - 1)) = 99999`.
- `u = 99995` satisfies `u = 5 (mod 9)` and gives `D = 2 * 99995 - 1 = 199989`.
- `t = 1668` gives `p = 99995 - 1668 = 98327` and `q = 99995 + 1668 = 101663`, both prime.
- `N = 98327 * 101663 = 9996217801` and `phi(N) = 9996217801 - 199989 = 9996017812`.
- Both `9996217801` and `9996017812` contain digits `{0, 1, 1, 2, 6, 7, 8, 9, 9, 9}`.

For `M = 10^27`, the winning band sits above the square root at `u = 31622776601684` (`t = 12652023`), producing `N = 999999999999852997905643327` and `phi(N) = 999999999999789752352439960`. Both numbers hold the exact same 27 digits.

Small non-semiprime traps exist below `10^6`: `N = 63 = 3^2 * 7` ties `21` at ratio `7 / 4`, and `N = 2817 = 3^2 * 313` achieves `313 / 208`. The linear sieve handles every `M <= 10^6` directly.

## Code

Exact ratio comparison uses 192-bit products so near-tie 27-digit candidates never lose precision.

```nim
proc cmpRatio(numerA: uint64; denomA: U128; numerB: uint64; denomB: U128): int {.inline.} =
  cmp192(mul64x128(numerA, denomB), mul64x128(numerB, denomA))
```

Each product stays below `2^154`, fitting safely in three `uint64` limbs.

The 15-digit histogram hashes a low block in five table lookups and four additions with zero loops.

```nim
proc hist15(value: uint64): uint64 {.inline.} =
  let c0 = value div 1000'u64
  let r0 = value - c0 * 1000'u64
  let c1 = c0 div 1000'u64
  let r1 = c0 - c1 * 1000'u64
  let c2 = c1 div 1000'u64
  let r2 = c1 - c2 * 1000'u64
  let c3 = c2 div 1000'u64
  let r3 = c2 - c3 * 1000'u64
  result = hist1000[int(r0)] + hist1000[int(r1)] + hist1000[int(r2)] + hist1000[int(r3)] + hist1000[int(c3)]
```

Keeping `value < 10^15` guarantees `c3 < 1000` and preserves leading zeros when the high block is nonzero.

The chunk sieve removes composite `u - t` and `u + t` values before running histogram checks or Miller-Rabin.

```nim
        if chunkLen >= 16:
          let uMod = curU
          for pIdx in 0 ..< sievePrimeCount:
            let prime = sievePrimes[pIdx]
            if prime >= safePrimeBound:
              break
            let inv6 = sieveInv6[pIdx]
            let uR = uMod mod prime
            let tR = curT mod prime
            let diff1 = (if uR >= tR: uR - tR else: uR + prime - tR)
            var pos1 = int((diff1 * inv6) mod prime)
            while pos1 < chunkLen:
              sieveBuf[pos1] = 1'u8
              pos1 += int(prime)
            let negU = (if uR == 0'u64: 0'u64 else: prime - uR)
            let diff2 = (if negU >= tR: negU - tR else: negU + prime - tR)
            var pos2 = int((diff2 * inv6) mod prime)
            while pos2 < chunkLen:
              sieveBuf[pos2] = 1'u8
              pos2 += int(prime)
```

Stopping at `safePrimeBound = curU - chunkEndT` prevents the sieve from crossing off a true prime factor equal to a sieve prime.

When the high halves match, the permutation check skips `histExact` completely and compares the two 15-digit low halves.

```nim
            var isMatch = false
            if nHi == pHi:
              if nHi > 0'u64:
                isMatch = hist15(nLo) == hist15(pLo)
              else:
                isMatch = histExact(nLo) == histExact(pLo)
            elif pHi > 0'u64:
              if nHi != cachedNHi:
                cachedNHi = nHi
                cachedHistNHi = histExact(nHi)
              if pHi != cachedPHi:
                cachedPHi = pHi
                cachedHistPHi = histExact(pHi)
              isMatch = (cachedHistNHi + hist15(nLo)) == (cachedHistPHi + hist15(pLo))
```

Whenever `nHi` and `pHi` differ in digit length, their total lane sums differ by `1`, so equality rejects the pair automatically.

## Complexity

The table reports time and space for each phase of the program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input and output buffers | `O(log M)` | `256 KB` |
| Small-`M` exact sieve (`M <= 10^6`) | `O(M)` | `O(M)` |
| Histogram and prime table setup | `O(P log log P)` for `P = 4000` | `18 KB` |
| Chunk sieve and histogram scan | `O(K log log P)` over `K` surviving `t` steps | `128 KB` |
| Miller-Rabin on permutation hits | `O(H log^3 M)` for `H` hits | `O(1)` |

Total memory stays under `2 MB` for large `M`, and `K` is bounded by the first optimal band near `sqrt(M)`.

By contrast, a full totient sieve up to `10^27` requires astronomical time and memory. Narrowing the search to exact midpoint bands with a chunk sieve and packed digit counts solves 27-digit inputs quickly.
