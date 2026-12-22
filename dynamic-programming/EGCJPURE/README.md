# EGCJPURE — Your Rank is Pure (EXTREME ver) (SPOJ)

Problem URL: https://www.spoj.com/problems/EGCJPURE/

## Problem

Given an integer $n$, count how many subsets $S \subseteq \{2, 3, \dots, n\}$ contain $n$ and reach $1$ when you repeatedly replace the current number by its 1-based rank in $S$. Return each count modulo $10^9 + 7$.

The input starts with an integer $T$, the number of test cases. Each of the next $T$ lines holds one integer $n$. For the $x$-th query (starting from $1$), output `Case #x: y`, where $y$ is the count modulo $10^9 + 7$.

The table below lists the problem constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases ($T$) | $T < 10^5$ |
| Query value ($n$) | $2 \le n \le 10^5$ |
| Modulus | $10^9 + 7$ |
| Time limit | 100 s |
| Memory limit | 1536 MB |
| Source limit | 5000 B |

Every answer stays within $0$ to $10^9 + 6$, and the largest query bounds the precomputed table.

Sample input:

```text
2
5
6
```

Sample output:

```text
Case #1: 5
Case #2: 8
```

## Idea

Sort the chain of ranks in reverse, like counting steps on a ladder where each jump cannot exceed the step width. The count for $n$ equals the sum of generalized Fibonacci numbers (sequences where each term depends on a fixed window back) across all chain lengths. Splitting the window size at $\sqrt{N}$ computes the whole answer table in $O(N \sqrt{N})$ time instead of the naive $O(N^2)$ or $O(N^3)$ dynamic program.

Small window sizes run a three-term recurrence directly. Large window sizes flip the summation order using a binomial series so only about $\sqrt{N}$ outer iterations remain. Together, both halves fill `answers[2..maxLimit]` in a single pass with three flat arrays.

## Why It Works

1. Let $dp[n][k]$ be the number of pure subsets of $\{2, \dots, n\}$ where $n$ has rank $k$. Then $dp[n][1] = 1$, and for $2 \le k < n$:
   $$dp[n][k] = \sum_{j=1}^{k-1} dp[k][j] \binom{n - k - 1}{k - j - 1}$$
2. Let $u = n - k - 1$ be the count of excluded elements in $\{2, \dots, n\}$. Defining $f(k, u) = dp[k + u + 1][k]$ gives:
   $$f(k, u) = \sum_{u'=0}^{k-2} f(k - 1 - u', u') \binom{u}{u'}, \qquad f(1, u) = 1$$
3. Let $F(x, y) = \sum_{k \ge 1, u \ge 0} f(k, u) \frac{x^u}{u!} y^k$ be the mixed generating function (a formal power series tracking $u$ exponentially and $k$ ordinarily). The recurrence becomes $F(x, y) = y e^x (1 + F(xy, y))$.
4. Unrolling that identity yields $F(x, y) = \sum_{d \ge 1} y^d \exp\!\left(x \cdot \frac{1 - y^d}{1 - y}\right)$. Summing $f(k, n - 1 - k)$ over $k$ collapses to:
   $$\text{ans}[n] = \sum_{q=2}^{n} [y^{n-q}] \frac{1 - y}{1 - 2y + y^q}$$
   where $q = d + 1$ for chain length $d$.
5. Split the sum at `splitPoint` $= \lfloor \sqrt{\text{maxLimit}} \rfloor$. For $2 \le q \le \text{splitPoint}$, each sequence $g_q(r)$ obeys $g_q(0) = g_q(1) = 1$, $g_q(r) = 2^{r-1}$ for $2 \le r < q$, and $g_q(r) = 2 g_q(r - 1) - g_q(r - q)$ for $r \ge q$.
6. For $q > \text{splitPoint}$, expand $\frac{1 - y}{1 - 2y + y^q}$ as $\sum_{p \ge 1} (-1)^{p-1} \frac{1 - y}{(1 - 2y)^p} y^{pq}$. Define $c(r, p) = [y^r] \frac{1 - y}{(1 - 2y)^p}$ and $T_p(n) = \sum_{q \ge \text{splitPoint}+1} c(n - pq, p)$. Then $p$ stops at $\lfloor \text{maxLimit} / (\text{splitPoint} + 1) \rfloor$, $c(r, p) = c(r, p - 1) + 2 c(r - 1, p)$, and $T_p(n) = c(n - p \cdot \text{baseQ}, p) + T_p(n - p)$.

The table below lists each symbol in the derivation and its role in the program.

| Symbol | Formula or definition | Program role |
| :--- | :--- | :--- |
| $q = d + 1$ | Chain length plus one ($2 \le q \le n$) | Window width in `smallQ` loop |
| $g_q(r)$ | $[y^r] \frac{1 - y}{1 - 2y + y^q}$ | Stored in `curSeq` during part 1 |
| $p$ | Series term index ($1 \le p \le \lfloor N / \text{baseQ} \rfloor$) | Outer loop index `powerIdx` in part 2 |
| $c(r, p)$ | $[y^r] \frac{1 - y}{(1 - 2y)^p}$ | Updated in place inside `binomSeq` |
| $T_p(n)$ | $\sum_{q \ge \text{baseQ}} c(n - pq, p)$ | Accumulated in `curSeq` at stride `powerIdx` |

Both series parts operate strictly in $[0, 10^9 + 6]$ using 32-bit signed integers with no overflow.

The table below shows the exact contribution of each $q$ term for $n = 2$ through $10$.

| $n$ | Contributions $g_q(n - q)$ for $q = 2, \dots, n$ | Total `ans[n]` |
| :--- | :--- | :--- |
| 2 | `1` | 1 |
| 3 | `1, 1` | 2 |
| 4 | `1, 1, 1` | 3 |
| 5 | `1, 2, 1, 1` | 5 |
| 6 | `1, 3, 2, 1, 1` | 8 |
| 7 | `1, 5, 4, 2, 1, 1` | 14 |
| 8 | `1, 8, 7, 4, 2, 1, 1` | 24 |
| 9 | `1, 13, 13, 8, 4, 2, 1, 1` | 43 |
| 10 | `1, 21, 24, 15, 8, 4, 2, 1, 1` | 77 |

Notice that $q = 2$ yields Fibonacci numbers, $q = 3$ yields Tribonacci numbers, and every column stays a power of two until $n = 2q$.

Guard note: doubling a residue in $[0, 10^9 + 6]$ reaches at most $2 \times 10^9 + 12$, which fits inside signed 32-bit integers (`int32.high` $= 2{,}147{,}483{,}647$). Subtracting `ModValue` on overflow and adding `ModValue` on underflow avoids 64-bit math and division.

## Code

Bulk input scanner — refills a 256 KiB buffer and parses non-negative integers by digit subtraction.

```nim
proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    inputPos = 0
    inputLen = readBuffer(stdin, addr inputBuf[0], BufSize)
    if inputLen <= 0:
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  result = true

proc readInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - FirstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  result = true
```

Each byte is inspected at most once, skipping spaces, tabs, carriage returns, and blank lines. Returning `false` at EOF handles inputs without a trailing newline. Total cost is linear in input bytes.

Buffered output writer — formats `Case #x: y\n` into a 256 KiB array and flushes before overflow.

```nim
proc flushOut() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc putChar(ch: char) {.inline.} =
  outputBuf[outputPos] = ch
  inc outputPos

proc putInt(value: int32) =
  var rem = value
  if rem == 0'i32:
    putChar('0')
    return
  var digitLen = 0
  while rem > 0'i32:
    let nextRem = rem div 10'i32
    digitBuf[digitLen] = char(FirstDigitCode + int(rem - nextRem * 10'i32))
    inc digitLen
    rem = nextRem
  while digitLen > 0:
    dec digitLen
    putChar(digitBuf[digitLen])

proc putCaseLine(caseNum: int32; answerVal: int32) =
  if outputPos + FlushMargin > BufSize:
    flushOut()
  for ch in CasePrefix:
    putChar(ch)
  putInt(caseNum)
  putChar(':')
  putChar(' ')
  putInt(answerVal)
  putChar('\n')
```

`FlushMargin = 40` exceeds the longest possible line (24 bytes). Formatting digits into `digitBuf` avoids heap allocations across $99{,}999$ output lines. Total cost is linear in output bytes.

Part 1 (small window widths) — initializes `binomSeq` to $c(r, 1)$ and runs the three-term recurrence for `smallQ` from $2$ to `splitPoint`.

```nim
  binomSeq[0] = 1'i32
  if maxLimit >= 1:
    binomSeq[1] = 1'i32
    for pos in 2 .. maxLimit:
      var doubled = binomSeq[pos - 1] shl 1
      if doubled >= ModValue:
        doubled -= ModValue
      binomSeq[pos] = doubled
  var splitPoint = 1
  while (splitPoint + 1) * (splitPoint + 1) <= maxLimit:
    inc splitPoint
  let maxSmallQ = if splitPoint < maxLimit: splitPoint else: maxLimit
  for smallQ in 2 .. maxSmallQ:
    let upperBound = maxLimit - smallQ
    let prefixEnd = if smallQ - 1 < upperBound: smallQ - 1 else: upperBound
    for pos in 0 .. prefixEnd:
      let val = binomSeq[pos]
      curSeq[pos] = val
      addMod(result[pos + smallQ], val)
    for pos in smallQ .. upperBound:
      var doubled = curSeq[pos - 1] shl 1
      if doubled >= ModValue:
        doubled -= ModValue
      var nextVal = doubled - curSeq[pos - smallQ]
      if nextVal < 0'i32:
        nextVal += ModValue
      curSeq[pos] = nextVal
      addMod(result[pos + smallQ], nextVal)
```

For `pos < smallQ`, the delayed subtraction term is zero, so copying `binomSeq[pos]` seeds the window safely without bounds branches. The outer loop runs at most $\lfloor \sqrt{\text{maxLimit}} \rfloor$ times and costs $O(N \sqrt{N})$.

Part 2 (large window widths) — expands $q \ge \text{splitPoint} + 1$ in powers of `powerIdx`, updating `binomSeq`, `curSeq`, and `result` in one pass.

```nim
  let baseQ = splitPoint + 1
  if baseQ <= maxLimit:
    let maxPower = maxLimit div baseQ
    for powerIdx in 1 .. maxPower:
      let baseOffset = powerIdx * baseQ
      let upperBound = maxLimit - baseOffset
      let isOdd = (powerIdx and 1) == 1
      curSeq[0] = binomSeq[0]
      if isOdd:
        addMod(result[baseOffset], curSeq[0])
      else:
        subMod(result[baseOffset], curSeq[0])
      for pos in 1 .. upperBound:
        if powerIdx > 1:
          var doubled = binomSeq[pos - 1] shl 1
          if doubled >= ModValue:
            doubled -= ModValue
          addMod(binomSeq[pos], doubled)
        var totalVal = binomSeq[pos]
        if pos >= powerIdx:
          addMod(totalVal, curSeq[pos - powerIdx])
        curSeq[pos] = totalVal
        if isOdd:
          addMod(result[pos + baseOffset], totalVal)
        else:
          subMod(result[pos + baseOffset], totalVal)
```

`binomSeq[pos]` is updated left to right so `binomSeq[pos - 1]` already holds $c(r - 1, p)$ while `binomSeq[pos]` still holds $c(r, p - 1)$. `curSeq[pos]` reuses the scratch array from part 1 and folds stride `powerIdx` sums in place. The loop runs at most $\lfloor \sqrt{\text{maxLimit}} \rfloor$ times and costs $O(N \sqrt{N})$.

Driver — reads all queries once to find `maxLimit`, computes the table once, and streams every formatted answer.

```nim
proc solveMain() =
  var queryCount = 0
  if not readInt(queryCount) or queryCount <= 0:
    return
  var queries = newSeq[int32](queryCount)
  var actualCount = 0
  var maxLimit = 0
  for idx in 0 ..< queryCount:
    var queryVal = 0
    if not readInt(queryVal):
      break
    queries[actualCount] = int32(queryVal)
    inc actualCount
    if queryVal > maxLimit:
      maxLimit = queryVal
  if actualCount == 0:
    return
  let answers = computeAnswers(maxLimit)
  for idx in 0 ..< actualCount:
    putCaseLine(int32(idx + 1), answers[int(queries[idx])])
  flushOut()
```

Sizing the table to `maxLimit` avoids wasted work on small inputs and stops on `queryCount <= 0` or premature EOF.

## Complexity

Let $N$ be the largest queried $n$ (at most $10^5$) and $T$ be the number of queries (less than $10^5$). The table below breaks down time and space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | $O(\text{input bytes})$ | $O(T)$ queries plus 256 KiB buffer |
| Seed `binomSeq` | $O(N)$ | $O(N)$ |
| Part 1 ($2 \le q \le \sqrt{N}$) | $O(N \sqrt{N})$ | $O(N)$ (`curSeq`, `result`) |
| Part 2 ($q > \sqrt{N}$) | $O(N \sqrt{N})$ | reuses `binomSeq`, `curSeq`, `result` |
| Output formatting | $O(\text{output bytes})$ | 256 KiB buffer |
| Total | $O(N \sqrt{N} + T)$ | $O(N + T)$ |

The total cost is $O(N \sqrt{N} + T)$ time and $O(N + T)$ space, roughly 1.6 MB for three `int32` arrays of length $10^5 + 1$ plus queries. The naive $O(N^3)$ dynamic program cannot finish within the 100 s limit for $N = 10^5$.
