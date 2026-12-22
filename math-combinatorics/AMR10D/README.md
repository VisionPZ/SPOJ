# AMR10D — Soccer Teams (SPOJ)

<https://www.spoj.com/problems/AMR10D/>

## Problem

Given counts of nonzero digits 1 through 9, add any number of zeros and arrange all digits into a positive multiple of 11. Print the minimum digit length of that multiple, or `-1` when no arrangement works.

Input starts with an integer $T$. Each of the next $T$ lines holds 9 integers $d[1]$ through $d[9]$, the count of each digit from 1 to 9.

Output prints $T$ lines. Each line holds the shortest length of a valid multiple of 11 without leading zeros, or `-1` if none exists.

The table below lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases $T$ | $1 \le T \le 100$ |
| Total nonzero digits $N$ | $1 \le d[1] + \dots + d[9] \le 100$ |
| Time limit | 1000 ms |
| Source size | 50000 B |
| Memory limit | 1536 MB |

All counts stay small, so every answer is either `-1` or an integer between 2 and 199.

Sample input:

```text
2
2 0 0 0 0 0 0 0 0
0 1 0 0 0 0 0 0 1
```

Sample output:

```text
2
3
```

## Idea

Think of placing digits into two alternating baskets, like dealing cards left and right into even and odd slots. A number is divisible by 11 when the two basket sums agree modulo 11.

Zeros add zero to either basket, so they act as free spacers between nonzero digits. The program runs a 128-bit bitmask dynamic programming (DP) table over 11 remainders to find every reachable basket size with the matching sum.

It then computes the shortest length directly from each reachable size. Trying all $2^N$ subsets directly takes exponential time, whereas this DP runs in $O(11 N)$ bit operations per case.

The bitmask approach checks every valid split in microseconds per test case.

## Why It Works

Let $N = \sum_{k=1}^{9} d[k]$ be the count of nonzero digits and $S = \sum_{k=1}^{9} k \cdot d[k]$ be their sum.

1. Assign each nonzero digit to the even-indexed basket ($+$) or the odd-indexed basket ($-$), counting positions from 0 on the left.
2. Divisibility by 11 requires $A - B \equiv 0 \pmod{11}$, where $A$ is the $+$ sum and $B = S - A$ is the $-$ sum.
3. Rewriting gives $2A \equiv S \pmod{11}$. Multiplying by $6$ (the inverse of $2$ modulo 11) gives the unique target $A \equiv 6S \pmod{11}$.
4. A number of length $L$ has $\lceil L / 2 \rceil$ even slots and $\lfloor L / 2 \rfloor$ odd slots. Assign the larger basket $a = \max(p, q)$ to even slots. Because $N \ge 1$, we have $a \ge 1$, so slot 0 is never zero.
5. Fitting $a$ digits into even slots needs $L \ge 2a - 1$. Fitting $b = N - a$ digits into odd slots needs $L \ge 2b$.
6. Filling unused slots with zeros produces a valid multiple of 11 of length $L = \max(2a - 1, 2b)$.

The table below summarizes the key quantities in the reduction.

| Term | Formula | Role |
| :--- | :--- | :--- |
| Total count $N$ | $\sum_{k=1}^{9} d[k]$ | Number of nonzero digits to place |
| Total sum $S$ | $\sum_{k=1}^{9} k \cdot d[k]$ | Sum of both baskets combined |
| Target remainder | $6S \bmod 11$ | Required sum of the chosen basket modulo 11 |
| Larger basket size $a$ | $\max(p, N - p)$ | Basket assigned to even positions starting at index 0 |
| Minimum length $L$ | $\max(2a - 1, 2(N - a))$ | Shortest arrangement with no leading zero |

Every valid number corresponds to one reachable basket pair $(p, N - p)$ with sum congruent to $6S \pmod{11}$.

Trace `1 1 0 0 0 0 0 1 0`, which gives digits `{1, 2, 8}`. Here $N = 3$, $S = 11$, and target remainder is $0$.

- Start with remainder `0` reachable at size `{0}`.
- After digit `1`, remainders map to `{0: [0], 1: [1]}`.
- After digit `2`, remainders map to `{0: [0], 1: [1], 2: [1], 3: [2]}`.
- After digit `8`, remainders map to `{0: [0, 3], 1: [1], 2: [1], 3: [2], 8: [1], 9: [2], 10: [2]}`.

Only sizes `0` and `3` hit target remainder `0`. Both give $a = 3$ and $b = 0$, so $L = \max(5, 0) = 5$. Placing `{1, 2, 8}` in even slots and zeros in odd slots gives `10208`, and $10208 = 11 \times 928$.

Because $N \le 100$, sizes `0..63` fit in `lowBits` and sizes `64..100` fit in `highBits`, with no overflow and no division inside the DP loop.

## Code

The DP function stores all reachable subset sizes for each remainder `0..10` across two 64-bit masks.

```nim
proc solveCase(counts: array[10, int]): int =
  var totalCount = 0
  var totalSum = 0
  for digit in 1..9:
    totalCount += counts[digit]
    totalSum += digit * counts[digit]
  let targetRem = (totalSum * 6) mod 11
  var lowBits: array[11, uint64]
  var highBits: array[11, uint64]
  lowBits[0] = 1'u64
  for digit in 1..9:
    for copyIdx in 0..<counts[digit]:
      var nextLow = lowBits
      var nextHigh = highBits
      for rem in 0..10:
        let prevLow = lowBits[rem]
        let prevHigh = highBits[rem]
        if prevLow != 0'u64 or prevHigh != 0'u64:
          let sumRem = rem + digit
          let nextRem = if sumRem >= 11: sumRem - 11 else: sumRem
          nextLow[nextRem] = nextLow[nextRem] or (prevLow shl 1)
          nextHigh[nextRem] = nextHigh[nextRem] or (prevHigh shl 1) or (prevLow shr 63)
      lowBits = nextLow
      highBits = nextHigh
```

Copying `lowBits` and `highBits` into `nextLow` and `nextHigh` prevents one digit copy from counting twice. The expression `prevLow shr 63` carries bit 63 across into bit 0 of `highBits`. Total cost is $O(11 N)$ per case.

The second half scans all possible basket sizes up to `totalCount` and picks the minimum valid length.

```nim
  let targetLow = lowBits[targetRem]
  let targetHigh = highBits[targetRem]
  var bestLen = Sentinel
  for posCount in 0..totalCount:
    let reachable =
      if posCount < 64:
        ((targetLow shr posCount) and 1'u64) != 0'u64
      else:
        ((targetHigh shr (posCount - 64)) and 1'u64) != 0'u64
    if reachable:
      let negCount = totalCount - posCount
      let larger = if posCount >= negCount: posCount else: negCount
      let smaller = totalCount - larger
      let oddLen = larger * 2 - 1
      let evenLen = smaller * 2
      let candidate = if oddLen > evenLen: oddLen else: evenLen
      if candidate < bestLen:
        bestLen = candidate
  if bestLen == Sentinel:
    return -1
  bestLen
```

Splitting the bit lookup at `64` keeps every shift strictly below the 64-bit word width. Choosing `larger` for the even slots avoids any leading zero and guarantees the shortest arrangement. Total cost is $O(N)$ per case.

Input reads the stream once into `inputBuf`, and output flushes in 256 KiB chunks through `outputBuf`.

```nim
proc loadInput() =
  var chunk: array[ChunkSize, char]
  while true:
    let got = readBuffer(stdin, addr chunk[0], ChunkSize)
    if got <= 0:
      break
    let prevLen = inputBuf.len
    inputBuf.setLen(prevLen + got)
    copyMem(addr inputBuf[prevLen], addr chunk[0], got)
```

Bulk reading handles arbitrary whitespace, tabs, blank lines, and missing final newlines without per-line overhead.

## Complexity

Let $M = 11$ be the modulus and $N \le 100$ be the number of nonzero digits in one test case.

- DP transitions: $O(M \cdot N)$ time per test case, or $O(T \cdot M \cdot N)$ total.
- Answer scan: $O(N)$ time per test case.
- Space: $O(M)$ words (176 bytes) for the DP tables, plus $O(\text{input})$ bytes for the input buffer and a fixed 256 KiB output buffer.

A brute-force subset check uses $O(2^N)$ time per case, which fails once $N$ passes 25. Bitmask DP finishes the full bound $T = 100, N = 100$ with roughly $1.1 \times 10^5$ simple bit operations.
