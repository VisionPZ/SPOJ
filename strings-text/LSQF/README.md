# LSQF — Longest Square Factor (SPOJ)

Source: https://www.spoj.com/problems/LSQF/

## Problem

Read a single lowercase English string `s` of length `n <= 10^5`. Find the longest string `x` such that `xx` is a contiguous substring of `s`.

When several strings `x` share the maximum length, print the lexicographically smallest one. Print the length of `x` on line one and `x` on line two.

The problem guarantees that at least one square exists in every test case. Time limit is 1000 ms and source limit is 50000 bytes.

## Idea

Every square `s[i .. i + 2k - 1]` of half-length `k` splits into two equal halves of length `k`. Place anchor positions at every multiple of `k`: `0, k, 2k, ...`.

The left half `[i, i + k - 1]` contains `k` consecutive indices, so it hits exactly one anchor `a`. That anchor matches `a + k` in the right half.

Compute two match lengths from the pair `(a, a + k)`:

The table below lists the two queries used at each anchor.

| Query | Meaning | Source array |
| :--- | :--- | :--- |
| `fwdMatch` | longest common prefix of `s[a..]` and `s[a + k..]` | forward suffix array |
| `backMatch` | longest common suffix of `s[..a - 1]` and `s[..a + k - 1]` | reversed suffix array |

Both queries finish in constant time with a sparse table over Kasai's LCP array.

The anchor produces a valid square of half-length `k` when `fwdMatch + backMatch >= k`. Valid start indices form the interval `[max(a - backMatch, a - k + 1), min(a + fwdMatch - k, a)]`.

Test `k` from `n div 2` down to `1`. The first `k` with any valid interval is the maximum half-length, and rank comparisons break ties across that single `k`.

## Why It Works

For any square starting at `i` with half-length `k`, the range `[i, i + k - 1]` holds one multiple `a` of `k`. Every index `j` in `[i, i + k - 1]` obeys `s[j] = s[j + k]`.

So `fwdMatch` reaches at least `i + k - a`, and `backMatch` reaches at least `a - i`. Adding both gives `fwdMatch + backMatch >= k`, and `i` lands inside `[lo, hi]`.

Conversely, any `i` inside `[lo, hi]` keeps `[i, i + k - 1]` inside the matching run `[a - backMatch, a + fwdMatch - 1]`. Every pair `(j, j + k)` inside `[i, i + k - 1]` matches, so `s[i .. i + k - 1]` equals `s[i + k .. i + 2k - 1]`.

Tie-breaking needs no extra structure. Because `[lo, hi]` stays inside `[a - k + 1, a]`, intervals from distinct anchors of the same `k` never overlap.

Scanning every `pos` in `[lo, hi]` visits at most `n` positions in total for the winning `k`. Comparing `fwdRank[pos]` orders equal-length substrings directly because two distinct length-`k` strings differ before their end.

## Code

The suffix builder uses prefix doubling with counting sort, Kasai's LCP loop, and a flattened sparse table.

```nim
proc queryLcp(rankData: seq[int32], sparseData: seq[int32], posA, posB: int): int {.inline.} =
  var ra = int(rankData[posA])
  var rb = int(rankData[posB])
  if ra > rb:
    swap(ra, rb)
  let length = rb - ra
  let lvl = int(logTable[length])
  let rowOff = lvl * stride
  let firstVal = int(sparseData[rowOff + ra])
  let secondVal = int(sparseData[rowOff + rb - (1 shl lvl)])
  if firstVal < secondVal: firstVal else: secondVal
```

The main loop descends over `halfLen`, skips anchors with mismatched bytes, and records the best rank for the winning `halfLen`.

```nim
  while halfLen >= 1:
    var anchor = 0
    while anchor + halfLen < textLen:
      if letters[anchor] == letters[anchor + halfLen]:
        let fwdMatch = queryLcp(fwdRank, fwdSparse, anchor, anchor + halfLen)
        var backMatch = 0
        if anchor > 0 and letters[anchor - 1] == letters[anchor + halfLen - 1]:
          backMatch = queryLcp(revRank, revSparse, textLen - anchor, textLen - anchor - halfLen)
        if fwdMatch + backMatch >= halfLen:
          var lo = anchor - backMatch
          let minLo = anchor - halfLen + 1
          if lo < minLo:
            lo = minLo
          var hi = anchor + fwdMatch - halfLen
          if hi > anchor:
            hi = anchor
          if lo <= hi:
            bestLen = halfLen
            var pos = lo
            while pos <= hi:
              if bestPos < 0 or fwdRank[pos] < fwdRank[bestPos]:
                bestPos = pos
              inc pos
      anchor += halfLen
    if bestLen > 0:
      break
    dec halfLen
```

The input reader streams chunks into a fixed byte buffer and extracts lowercase ASCII letters without `readAll`. The output writer buffers characters into a 256 KiB array and flushes once at the end.

## Complexity

The table below summarizes time and memory for every stage of the solver.

| Stage | Time | Space |
| :--- | :--- | :--- |
| Prefix-doubling suffix array (forward and reversed) | `O(n log n)` | `O(n)` |
| Kasai LCP and sparse table construction | `O(n log n)` | `O(n log n)` |
| Anchor search across `k = n div 2 .. 1` | `O(n log n)` | `O(1)` |
| Disjoint interval scan for the winning `k` | `O(n)` | `O(1)` |

Total time is `O(n log n)` and total space is `O(n log n)` with 32-bit integers, about 14 MB for `n = 10^5`. The slowest adversarial case runs in 28 ms under plain Nim 0.19.4, well below the 1000 ms limit.
