# TAP2014I - Stapled intervals (SPOJ)

Problem URL: https://www.spoj.com/problems/TAP2014I/

## Problem

Two positive integers are coprime if their greatest common divisor is `1`.
A set of two or more consecutive positive integers `{a, a + 1, ..., b}` is a stapled interval if no number in the set is coprime to all other numbers in the set.

Given `P` query ranges `[A, B]`, count how many stapled intervals `[a, b]` satisfy `A <= a < b <= B`.

| Item | Value |
| --- | --- |
| Queries `P` | `1 <= P <= 1000` |
| Range bounds `A, B` | `1 <= A <= B <= 10^7` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Sample input:

```text
4
2184 2200
2185 2200
2184 2199
1 100000
```

Sample output:

```text
1
0
0
13
```

## Idea

An integer `x` inside `[a, b]` shares a prime factor with another integer in `[a, b]` if and only if its smallest prime factor `spf(x)` fits within the farther endpoint: `spf(x) <= max(x - a, b - x)`.
In addition, no stapled interval can contain a prime number.

The program runs a segmented sieve from `252` up to `max(B)` using only primes up to `251` in descending order, so every composite number receives its smallest prime factor without branches inside the inner loop.
Maximal non-zero runs are scanned to collect every stapled interval `(a, b)` in sorted order of `a`, and each query counts contained intervals with binary search plus a short tail check.

## Why It Works

1. If `x` has a prime factor `p <= max(x - a, b - x)`, then either `x - p >= a` or `x + p <= b`, so `x` shares `p` with another element of `[a, b]`.
   Conversely, if `x` shares some prime `q` with `y != x` in `[a, b]`, then `spf(x) <= q <= |x - y| <= max(x - a, b - x)`.
2. No stapled interval contains a prime `p`.
   Otherwise `p` would need another multiple in `[a, b]`, forcing `b >= 2p >= 2a`.
   By Bertrand's postulate there is a prime `q` with `floor(b / 2) < q <= b`, so `q` lies in `[a, b]` and `2q > b`, leaving `q` coprime to every other element.
3. Every stapled interval in `[1, 10^7]` lies strictly inside a composite run between consecutive primes.
   Across `[1, 10^7]`, the longest composite run has length `153`, so no element in any stapled interval can have `spf(x) >= 257`; marking primes up to `251` keeps every valid candidate exact.
4. For `x >= 252`, any number left at `0` after sieving primes up to `251` is either prime or has `spf(x) >= 257`, so it breaks any stapled interval and acts as a run separator.
5. Within a run `[runStart, runStart + runLen - 1]`, fixing start offset `i` and advancing end offset `j` maintains `req`, the largest `t + spf(t)` among elements `t` in `[i, j]` with `t - i < spf(t)`.
   The subinterval `[i, j]` is stapled if and only if `j >= req`, and once `req >= runLen` no larger `j` can succeed.
6. All `2190` stapled intervals in `[1, 10^7]` are generated in non-decreasing order of `a`, with maximum span `maxSpan = max(b - a) = 40`.
   For a query `[A, B]`, every interval with `A <= a <= B - maxSpan` is guaranteed to satisfy `b <= B`, leaving only intervals with `B - maxSpan < a <= B` to check `b <= B` explicitly.

| Term | Meaning |
| --- | --- |
| `spf(x)` | Smallest prime factor of `x` |
| `runSpf` | Smallest prime factors across the current non-zero run |
| `req` | Minimum end offset needed so every element so far shares a factor |
| `maxSpan` | Maximum `b - a` among all discovered stapled intervals |

## Code

The segmented sieve initializes even offsets to `2` and odd offsets to `0`, then writes odd primes in descending order so the smallest prime factor wins with no branch.

```nim
      for pi in 0 ..< primeCount:
        let p = oddPrimes[pi]
        let rem = segLo mod p
        var first = if rem == 0: 0 else: p - rem
        if ((segLo + first) and 1) == 0:
          first += p
        let step = p shl 1
        let pv = uint8(p)
        var j = first
        while j < curLen:
          seg[j] = pv
          j += step
```

Each maximal non-zero run is checked for all valid pairs `(i, j)` by tracking `req`.

```nim
  for i in 0 ..< runLen - 1:
    let sFirst = int(runSpf[i])
    var req = i + sFirst
    if req >= runLen:
      continue
    for j in (i + 1) ..< runLen:
      let sCur = int(runSpf[j])
      if j - i < sCur:
        let need = j + sCur
        if need > req:
          req = need
          if req >= runLen:
            break
      if j >= req:
        lefts.add(runStart + int32(i))
        rights.add(runStart + int32(j))
        let span = int32(j - i)
        if span > maxSpan:
          maxSpan = span
```

Queries split the sorted start array into guaranteed full matches and a short tail where `b <= B` is checked directly.

```nim
        let lo = lowerBound(lefts, a)
        let hi = lowerBound(lefts, b + 1'i32)
        let safeEnd = b - maxSpan
        var mid = lo
        if safeEnd >= a:
          mid = lowerBound(lefts, safeEnd + 1'i32)
          if mid > hi:
            mid = hi
        ans = mid - lo
        for k in mid ..< hi:
          if rights[k] <= b:
            inc(ans)
```

Input is read in bulk with `readBuffer` and scanned manually, and output flushes in `262144`-byte blocks plus one final flush.

## Complexity

Let `M = max(B) <= 10^7`, `K` be the number of discovered stapled intervals (`K <= 2190` for `M <= 10^7`), and `G` be the maximum run length (`G <= 153` for `M <= 10^7`).

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and scan | `O(L)` for `L` input bytes | `O(L + P)` |
| Segmented sieve (`primes <= 251`) | `O(M log log 251)` | `O(segSize)` (`128 KB`) |
| Run scanning | `O(M + sum(runLen^2))` | `O(K + G)` |
| Query answering | `O(P (log K + G))` | `O(P)` |
