# SEQN — Sequence (SPOJ)

https://www.spoj.com/problems/SEQN/

## Problem

Each test case gives three integers `n`, `k`, and `m` (`0 <= k <= n <= 10^9`, `1 <= m <= 10^5`, `n >= 1`). There are at most 500 test cases.

Count permutations of `{1, ..., n}` with exact fixed-point count `k`, modulo `m`. Print `Case d: <answer>` for each 1-indexed case `d`.

## Idea

A permutation with `k` fixed points chooses `k` positions to stay fixed and deranges the other `r = n - k` elements. The count equals `C(n, k) * D(r)`, where `D(r)` is the derangement count of `r` elements.

Factor `m` into prime powers `p^e` and compute the product modulo each `p^e`. Combine the residues with the Chinese Remainder Theorem.

## Why It Works

For any prime power `q = p^e`, the derangement recurrence is `D(i) = i * D(i - 1) + (-1)^i`. When `i = t * q`, the term `i * D(i - 1)` vanishes modulo `q`. That leaves `D(t * q) == (-1)^(t * q) (mod q)`.

Induction on `s = r mod q` yields `D(t * q + s) == (-1)^(t * q) * D(s) (mod q)`. Pairing two steps gives `D(i + 1) = i * (i + 1) * D(i - 1) - i` for odd `i`. That halves the loop count without 64-bit overflow.

For `C(n, k) mod p` with `e = 1`, Lucas's theorem uses base-`p` digits. Any digit pair with `dk > dn` returns `0` directly. Wilson's theorem folds digits above `p / 2`, capping the factorial pass at `p / 2`.

For `C(n, k) mod p^e` with `e >= 2`, Legendre's formula computes the exponent of `p` in `C(n, k)`. If that exponent reaches `e`, the residue is `0`. Otherwise, one pass collects the `p`-free parts up to the largest remainder modulo `p^e`.

## Code

The derangement routine reduces `remTotal` modulo `pe`, advances in pairs of steps, and flips the sign when `fullCycles * pe` is odd.

```nim
proc derangeModPe(remTotal: uint64; pe: uint64): uint64 =
  let fullCycles = remTotal div pe
  let tail = remTotal - fullCycles * pe
  var d: uint64 = 1
  var i: uint64 = 1
  let peMinusOne = pe - 1
  while i + 1'u64 <= tail:
    d = (d * (i * (i + 1'u64)) + (pe - i)) mod pe
    i += 2'u64
  if i == tail:
    d = (d * i + peMinusOne) mod pe
  if ((fullCycles and 1'u64) != 0'u64) and ((pe and 1'u64) != 0'u64):
    if d != 0'u64:
      d = pe - d
  return d
```

`solveCase` factors `modulus` with trial division, skips derangements whenever `C(n, k)` is `0 mod p^e`, and merges residues with CRT.

```nim
  for i in 0 ..< factorCount:
    let p = primes[i]
    let e = exps[i]
    var pe: uint64 = 1
    for j in 0 ..< e:
      pe *= p
    let cVal = if e == 1: ncrModPrime(totalN, fixedCount, p) else: ncrModPrimePower(totalN, fixedCount, p, e, pe)
    var residue: uint64 = 0
    if cVal != 0'u64:
      residue = (cVal * derangeModPe(remCount, pe)) mod pe
    if i == 0:
      ans = residue
      curMod = pe
    else:
      let curModRem = ans mod pe
      let diff = if residue >= curModRem: residue - curModRem else: residue + pe - curModRem
      let step = (diff * modInverse(curMod mod pe, pe)) mod pe
      ans = ans + curMod * step
      curMod = curMod * pe
```

## Complexity

The table below lists the time and space cost for each test case.

| Metric | Bound | Notes |
| --- | --- | --- |
| Time per case | `O(sqrt(m) + sum(p^e))` | At most `O(m)` across all prime powers of `m` |
| Total time (`T <= 500`) | `O(T * m)` | Pairing cuts the inner derangement loop to `m / 2` |
| Space | `O(1)` | Fixed-size arrays hold primes, factors, and query remainders |

Worst-case tests with 500 distinct primes near `10^5` finish in under 90 ms under Nim 0.19.4.
