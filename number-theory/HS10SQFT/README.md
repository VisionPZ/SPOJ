# HS10SQFT — Almost square factorisation (SPOJ)

<https://www.spoj.com/problems/HS10SQFT/>

## Problem

Given up to 1000 positive integers $n < 2^{62}$, print every representation $n = (a^2 - 1)(b^2 - 1)$ with integers $1 < a \le b$.

Order representations by increasing $a$. When no pair $(a, b)$ exists, print `For n=<n> there is no almost square factorisation.` for that case.

## Idea

Because $a \le b$, the smaller factor satisfies $a^2 - 1 \le \sqrt{n}$. For $n < 2^{62}$, that bounds $a \le 46340$.

Instead of factoring each $n$, the program precomputes exact divisibility constants for every $a^2 - 1$ with $2 \le a \le 46340$. Each query then tests candidate divisors using multiplication, optional bit rotation, and one unsigned comparison.

The table splits roots by parity so each side avoids branches and skips impossible residue classes.

| Parity of $a$ | Divisor form $d = a^2 - 1$ | Entries | Step when $3 \nmid n$ |
| :--- | :--- | ---: | :--- |
| Even ($2, 4, \dots, 46340$) | Odd ($d \equiv 3 \pmod 4$) | 23170 | Start at index 2, step by 3 |
| Odd ($3, 5, \dots, 46339$) | Multiple of 8 ($d = 2^s \cdot m$) | 23169 | Start at index 0, step by 3 |

The parity split skips all odd roots when $8 \nmid n$ and cuts the scan to one third when $3 \nmid n$.

## Why It Works

For any divisor $d = 2^s \cdot m$ with odd $m$, let $inv = m^{-1} \pmod{2^{64}}$ and $lim = \lfloor (2^{64} - 1) / d \rfloor$.

For even $a$, $s = 0$ and $d$ is odd. If $n = d \cdot q$, then $n \cdot inv \equiv q \pmod{2^{64}}$ with $q \le lim$. Conversely, if $q = n \cdot inv \bmod 2^{64} \le lim$, then $d \cdot q < 2^{64}$ holds with no wraparound, so $n = d \cdot q$ holds exactly.

For odd $a$, $s \ge 3$. Multiplying by $inv$ leaves the lowest $s$ bits zero if and only if $2^s \mid n$. Rotating right by $s$ moves any nonzero low bit into the top $s$ bits, making the rotated value exceed $lim$.

When $d$ divides $n$, the candidate quotient $q = n / d$ needs $q + 1$ to be a perfect square. A 4-bit residue mask `0x213` rejects non-squares mod 16 before calling integer binary-search `isqrt`.

Because $d \le \sqrt{n}$, the matching quotient satisfies $q \ge d$, so the second root always satisfies $b \ge a$.

## Code

First, `initTables` precomputes the modular inverses, upper bounds, and trailing-zero shifts for both parity tables.

```nim
proc modInv(val: uint64): uint64 =
  result = 1
  for i in 0..5: result *= 2'u64 - val * result
proc initTables() =
  let maxVal = not 0'u64
  for i in 0..<23170:
    let root = uint64((i + 1) shl 1)
    let divVal = root * root - 1
    evens[i] = Entry(inv: modInv(divVal), lim: maxVal div divVal)
  for i in 0..<23169:
    let root = uint64((i shl 1) + 3)
    let divVal = root * root - 1
    var part = divVal
    var bits = 0
    while (part and 1) == 0:
      part = part shr 1
      inc bits
    odds[i] = Entry(inv: modInv(part), lim: maxVal div divVal)
    shifts[i] = uint8(bits)
```

Both scan loops run the exact divisibility check without 64-bit integer division, calling `tryHit` only on divisors of $n$.

```nim
proc tryHit(first, quot: uint64) =
  let val = quot + 1
  if ((0x213'u64 shr (val and 15)) and 1) == 0: return
  let root = isqrt(val)
  if root * root == val: hits.add((first, root))
```

```nim
proc scanEven(target: uint64, lim, start, step: int) =
  var i = start
  while i < lim:
    let quot = target * evens[i].inv
    if quot <= evens[i].lim: tryHit(uint64((i + 1) shl 1), quot)
    inc i, step
proc scanOdd(target: uint64, lim, start, step: int) =
  var i = start
  while i < lim:
    let bits = int(shifts[i])
    let prod = target * odds[i].inv
    let quot = (prod shr bits) or (prod shl (64 - bits))
    if quot <= odds[i].lim: tryHit(uint64((i shl 1) + 3), quot)
    inc i, step
```

Inside `main`, residue filters exclude impossible cases before scanning and insertion sort orders the small hit list by increasing $a$.

```nim
    let mod8 = target and 7
    if (mod8 == 0 or mod8 == 1 or mod8 == 5) and target mod 3 != 2:
      let limRoot = int(isqrt(isqrt(target) + 1))
      if limRoot >= 2:
        let step = if target mod 3 == 0: 1 else: 3
        scanEven(target, limRoot shr 1, if step == 1: 0 else: 2, step)
        if mod8 == 0 and limRoot >= 3:
          scanOdd(target, (limRoot - 1) shr 1, 0, step)
```

## Complexity

Let $R = \lfloor \sqrt{\sqrt{n} + 1} \rfloor \le 46340$ be the maximum candidate root and $H$ be the number of factorisations found for $n$.

- Precomputation: $O(R_{\max})$ time and memory for the 46339 table entries, roughly 765 KB total.
- Per test case: $O(R)$ time for the divisor scan, plus $O(\log n)$ per exact divisor hit for `isqrt` and $O(H^2)$ to sort the tiny hit list.
- Worst-case total: $O(T \cdot R_{\max})$ across $T \le 1000$ queries, with zero divisions inside the hot loop.
