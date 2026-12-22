# CHIGAME — Chinese game (SPOJ)

Problem URL: https://www.spoj.com/problems/CHIGAME/

## Problem

`N` players sit in a circle. Player `i` picks two integers `A_i` and `B_i`, where all pairs of `B_i` are coprime.

Initially, each player places `A_i` beans in front of the player on the left, and every player writes down the count received. In each later round, each player places `B_i` beans in front of the player on the right, and every player writes down the new total.

The game stops once there is a number `C` written in every notebook. Print the largest number of entries any player wrote strictly before `C`. Input ends with a single `0`.

| Item | Constraint or limit |
| --- | --- |
| Players `N` | `2 <= N <= 10` |
| Initial beans `A_i` | `0 <= A_i <= 10^6` |
| Step beans `B_i` | `2 <= B_i <= 100`, pairwise coprime |
| Winner count | `< 2^31` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Sample input:

```text
3
15 5
17 8
16 7
2
1 2
1 3
0
```

Sample output:

```text
3
0
```

## Idea

Each player writes an arithmetic progression `start_i + k * step_i` for `k >= 0`. Player `i` receives the initial pile from the player on the right (`i + 1`) and the repeating increment from the player on the left (`i - 1`).

The first number written by all players is the smallest integer `C >= max(start_i)` satisfying `C ≡ start_i (mod step_i)` for every player. Combine these congruences one at a time using the Chinese Remainder Theorem (CRT) in a tiny 4-limb base-`10^9` integer so the modulus never overflows 64 bits.

## Why It Works

1. Passing `A_i` to the left means player `i` starts with `start_i = A[(i + 1) mod N]`. Passing `B_i` to the right means player `i` adds `step_i = B[(i - 1) mod N]` each round.
2. Player `i` writes `C` if and only if `C >= start_i` and `C ≡ start_i (mod step_i)`, at round `(C - start_i) / step_i`.
3. Because every `step_i >= 2`, increasing `C` strictly increases `(C - start_i) / step_i` for every player. Thus the smallest common `C` uniquely minimizes the stopping round and gives the exact answer `max_i ((C - start_i) / step_i)`.
4. Up to 10 pairwise coprime values in `[2, 100]` can have a product above `2^64 - 1`, such as `99 * 97 * 95 * 94 * 91 * 89 * 83 * 79 * 73 * 71 = 23603487660041799510`. Storing `rem` and `modulus` in 4 base-`10^9` limbs (up to `10^36 - 1`) prevents overflow without bit tricks.
5. After each merge `x ≡ rem (mod modulus)` and `x ≡ a (mod b)`, the invariant `0 <= rem < modulus` holds. Reducing `m mod b` and using the extended Euclidean algorithm handles both coprime and shared-factor steps cleanly.
6. Once the single congruence `C ≡ rem (mod modulus)` is formed, lifting `rem` to the least integer `>= maxStart` gives the exact `C`. When `modulus > maxStart`, `C` is either `rem` or `rem + modulus`; when `modulus <= maxStart`, one remainder calculation finds the exact step.

Worked trace for the first sample (`N = 3`):

| Player `i` | `start_i = A[(i+1) mod 3]` | `step_i = B[(i-1) mod 3]` | First terms | Count before `31` |
| --- | --- | --- | --- | --- |
| `0` (Mark) | `17` | `7` | `17, 24, 31` | `2` |
| `1` (George) | `16` | `5` | `16, 21, 26, 31` | `3` |
| `2` (Mike) | `15` | `8` | `15, 23, 31` | `2` |

CRT combines `C ≡ 17 (mod 7)`, `C ≡ 16 (mod 5)`, and `C ≡ 15 (mod 8)` into `C ≡ 31 (mod 280)`. Since `31 >= 17`, `C = 31`, and the largest count is `3`.

## Code

Each player maps neighbor inputs into `startVal` and `stepVal`, merges congruences into `(rem, modulus)`, lifts `rem` to `maxStart`, and takes the maximum round count.

```nim
  var maxStart = 0'i64
  for idx in 0 ..< n:
    let rightIdx = (if idx + 1 == n: 0 else: idx + 1)
    let leftIdx = (if idx == 0: n - 1 else: idx - 1)
    let sVal = rawA[rightIdx]
    startVal[idx] = sVal
    stepVal[idx] = rawB[leftIdx]
    if sVal > maxStart:
      maxStart = sVal

  var rem: SmallBig
  var modulus: SmallBig
  setSmall(rem, 0'i64)
  setSmall(modulus, 1'i64)

  for idx in 0 ..< n:
    let b = stepVal[idx]
    let a = startVal[idx] mod b
    let mMod = modSmall(modulus, b)
    let rMod = modSmall(rem, b)
    var diff = a - rMod
    if diff < 0'i64:
      diff += b
    let g = gcdVal(mMod, b)
    if g == 1'i64:
      let inv = modInv(mMod, b)
      let t = (diff * inv) mod b
      addScaled(rem, modulus, t)
      mulSmall(modulus, b)
    else:
      let bRed = b div g
      if bRed > 1'i64:
        let inv = modInv(mMod div g, bRed)
        let t = ((diff div g) * inv) mod bRed
        addScaled(rem, modulus, t)
        mulSmall(modulus, bRed)
```

Every `b <= 100`, so `mMod`, `rMod`, `inv`, and `t` stay in small `int64` values, and `addScaled` / `mulSmall` never overflow signed 64-bit intermediates.

Lifting `rem` above `maxStart` handles both large and small moduli without multiplying by large quotients.

```nim
  var common = rem
  if modulus.count > 1 or modulus.limbs[0] > maxStart:
    let remVal = (if rem.count == 0: 0'i64 else: rem.limbs[0])
    if rem.count <= 1 and remVal < maxStart:
      addBig(common, modulus)
  else:
    let mVal = modulus.limbs[0]
    let rVal = (if rem.count == 0: 0'i64 else: rem.limbs[0])
    var gap = (maxStart - rVal) mod mVal
    if gap < 0'i64:
      gap += mVal
    let target = (if gap == 0'i64: maxStart else: maxStart + (mVal - gap))
    setSmall(common, target)
```

Computing `(common - startVal[i]) div stepVal[i]` with the same 4-limb type avoids overflow even if synthetic inputs exceed 64 bits.

Input and output use fixed 256 KiB buffers (`InputBufSize = 1 shl 18`, `OutputBufSize = 1 shl 18`), a hand whitespace-skipping integer scanner, and one final flush on exit.

## Complexity

Let `N <= 10` be the number of players, `B <= 100` the maximum step, and `L <= 4` the base-`10^9` limb count.

| Phase | Time | Space |
| --- | --- | --- |
| Read inputs and map neighbors | `O(N)` | `O(N)` |
| Iterative CRT merges | `O(N * (L + log B))` | `O(L)` |
| Lift `rem` to `maxStart` | `O(L)` | `O(L)` |
| Max round calculation | `O(N * L)` | `O(L)` |
| Total per test case | `O(N * (L + log B))` | `O(N + L)` |

Memory usage is constant (two 256 KiB I/O buffers plus fixed arrays) and runtime per test case is a few dozen integer operations.
