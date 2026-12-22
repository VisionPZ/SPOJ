# SPFIBO — Fibonacci Sequence (SPOJ)

<https://www.spoj.com/problems/SPFIBO/>

## Problem

Define $F_1 = 1$, $F_2 = 2$, and $F_i = F_{i-1} + F_{i-2}$ for $i > 2$.
Write every positive integer in Zeckendorf form by picking the largest fitting Fibonacci terms with no adjacent `1` bits.
Concatenate those bitstrings for $1, 2, 3, \dots$ and count the `1` bits in the first $N$ positions ($1 \le N \le 10^{15}$).

## Idea

Group positive integers by their Zeckendorf bit length $L$.
Every integer in $[F_L, F_{L+1} - 1]$ uses exact length $L$, giving $F_{L-1}$ integers and $L \cdot F_{L-1}$ bits.
Subtract complete blocks until the remaining count $r$ fits inside one block $L$.

Split $r$ into `fullNumbers = r div L` complete integers and `partialBits = r mod L` leading bits of the next integer.
Count all `1` bits in $[0, F_L + \text{fullNumbers} - 1]$ with a precomputed prefix table.
Finally, extract the first `partialBits` bits of $F_L + \text{fullNumbers}$ greedily.

The first four blocks show how bit lengths grow:

| Length $L$ | Bitstrings | Count | Bits | `1` bits |
| :---: | :---: | :---: | :---: | :---: |
| 1 | `1` | 1 | 1 | 1 |
| 2 | `10` | 1 | 2 | 1 |
| 3 | `100`, `101` | 2 | 6 | 3 |
| 4 | `1000`, `1001`, `1010` | 3 | 12 | 5 |

Block bit totals grow exponentially, so $N \le 10^{15}$ finishes inside length 63.

## Why It Works

Shift indexing so `fib[0] = 1`, `fib[1] = 1`, and `fib[i] = fib[i - 1] + fib[i - 2]`.
Let `onesPrefix[i]` hold the total `1` bits across all valid length-$i$ bitstrings (representing $[0, F_{i+1} - 1]$).
Each valid string starts with `0` followed by length $i-1$, or `10` followed by length $i-2$.

That split gives `onesPrefix[i] = onesPrefix[i - 1] + onesPrefix[i - 2] + fib[i - 1]`, since `fib[i - 1]` counts valid suffixes of length $i-2$.
Base values are `onesPrefix[0] = 0` for the empty string and `onesPrefix[1] = 1` for `0` and `1`.

Zeckendorf strings forbid adjacent `1` bits, so any suffix below weight $F_i$ sums to at most $F_i - 1$.
For any `limit`, splitting `[0, limit - 1]` at the largest `fib[i] <= limit` adds `onesPrefix[i - 1]` for `[0, fib[i] - 1]`.
Every remaining integer in `[fib[i], limit - 1]` has bit `i` set, adding `limit - fib[i]` before continuing downward.

At the boundary, `targetNumber = fib[blockLen] + fullNumbers` sits below `fib[blockLen + 1]`.
Thus `countOnesBelow(targetNumber)` covers every complete integer before the partial one.
Scanning weights from `fib[blockLen]` down by `partialBits` positions recovers the exact leading bits of `targetNumber`.

## Code

Precompute the Fibonacci weights and cumulative `1`-bit counts up to index 76:

```nim
proc initTables() =
  fib[0] = 1'i64
  fib[1] = 1'i64
  onesPrefix[0] = 0'i64
  onesPrefix[1] = 1'i64
  for i in 2 .. MaxFibIndex + 1:
    fib[i] = fib[i - 1] + fib[i - 2]
    onesPrefix[i] = onesPrefix[i - 1] + onesPrefix[i - 2] + fib[i - 1]
```

Count `1` bits across all integers strictly below `limitValue`:

```nim
proc countOnesBelow(limitValue: int64): int64 =
  var remaining = limitValue
  var totalOnes: int64 = 0
  for idx in countdown(MaxFibIndex, 1):
    if remaining >= fib[idx]:
      totalOnes = totalOnes + onesPrefix[idx - 1]
      remaining = remaining - fib[idx]
      totalOnes = totalOnes + remaining
  result = totalOnes
```

Locate the block length, sum all complete numbers, and scan the partial prefix:

```nim
proc countPrefixOnes(totalBits: int64): int64 =
  if totalBits <= 0'i64:
    return 0'i64
  var remainingBits = totalBits
  var blockLen = 1
  while blockLen <= MaxFibIndex:
    let blockCount = fib[blockLen - 1]
    let blockBits = int64(blockLen) * blockCount
    if remainingBits <= blockBits:
      break
    remainingBits = remainingBits - blockBits
    inc blockLen
  let fullNumbers = remainingBits div int64(blockLen)
  let partialBits = int(remainingBits mod int64(blockLen))
  let targetNumber = fib[blockLen] + fullNumbers
  var totalOnes = countOnesBelow(targetNumber)
  if partialBits > 0:
    var partialValue = targetNumber
    let stopIndex = blockLen - partialBits + 1
    for idx in countdown(blockLen, stopIndex):
      if partialValue >= fib[idx]:
        totalOnes = totalOnes + 1'i64
        partialValue = partialValue - fib[idx]
  result = totalOnes
```

## Complexity

Table setup, block search, `countOnesBelow`, and the partial scan each run at most `MaxFibIndex` (75) iterations, giving $O(\log N)$ time.
The two fixed `int64` arrays occupy $O(\log N)$ space (154 integers total).
For $N \le 10^{15}$, every intermediate sum stays below $2 \times 10^{17}$, fitting inside signed 64-bit integers without overflow.
