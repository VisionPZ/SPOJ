# PONY6 — Toward Infinity (SPOJ)

https://www.spoj.com/problems/PONY6/

## Problem

Each query gives a label, a non-negative exponent `k`, and an integer ratio `r` with `|r| > 1`. The program computes the exact infinite sum of `n^k / r^n` for `n >= 1` and prints it as a reduced fraction `N / D` with any minus sign on `N`.

Input begins with `T`. Each of the next `T` lines holds `S k r`, where `S` is a label with no spaces. Output prints `T` lines formatted as `S N / D`, where `D >= 1` and `gcd(|N|, D) = 1`.

This table lists the stated input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Queries `T` | `T <= 10000` |
| Exponent `k` | `0 <= k <= 50` |
| Ratio `r` | `1 < \|r\| <= 1000` |
| Time limit | `1s-5.5s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

The sample keeps the last fraction on one line in actual judge output.

```text
Input:
6
Case1: 0 2
Case2: 0 3
Case3: 0 -3
Label: 2 9
Otherlabel: 12 16
Biggest: 50 -555

Output:
Case1: 1 / 1
Case2: 1 / 2
Case3: -1 / 4
Label: 45 / 256
Otherlabel: 268201436794928 / 320361328125
Biggest: -71542844799237379223056641850683038399677651990786654293842285446351016224553939010882650681431892067495137019178862799169155069446928707568453465 / 7086055907083154841158073677533359179964732523333455695465110902606507148230087594593202747286906837896547848011111318621847552
```

## Idea

Think of the sum like reading coefficients off a lookup card instead of adding an endless stack of terms. For any `k >= 1`, the infinite series collapses to a finite polynomial numerator over `(r - 1)^(k + 1)`. We precompute the Eulerian number triangle (counts of permutations with a given number of rises) once and evaluate that polynomial with big integers in base `10^9`.

Because the denominator is `|r - 1|^(k + 1)`, its only prime factors come from `|r - 1| <= 1001`. Cancelling those small primes directly avoids a slow big-integer GCD (greatest common divisor). Summing the series term by term would never terminate exactly, and big-integer GCD would repeat heavy division on every query.

## Why It Works

1. For `k = 0` and `|r| > 1`, the geometric series equals `1 / (r - 1)`. Moving any minus sign to the numerator keeps `D = |r - 1| > 0`.
2. For `k >= 1` and `x = 1 / r`, the polylogarithm identity gives `sum(n^k * x^n) = x * A_k(x) / (1 - x)^(k + 1)`. Here `A_k(x) = sum_{j=0}^{k-1} E[k][j] * x^j` is the Eulerian polynomial.
3. Substituting `x = 1 / r` and clearing denominators produces `r * sum_{j=0}^{k-1} E[k][j] * r^j` over `(r - 1)^(k + 1)`. Because `E[k]` is palindromic, summing powers of `r` upward matches summing downward.
4. Splitting terms into even indices `evenSum` and odd indices `oddSum` keeps every Horner multiply-add non-negative. When `r = -q < 0`, the fraction becomes `(-1)^k * q * (evenSum - oddSum) / (q + 1)^(k + 1)`.
5. Any prime `p` dividing `r - 1` makes `r == 1 (mod p)`. Thus the numerator satisfies `N == 1 * sum E[k][j] == k! (mod p)`, so no prime `p > k` can divide `N`.
6. Each limb stores 9 decimal digits (`LimbBase = 10^9`). With `q^2 <= 10^6`, every multiply-add fits below `1.01 * 10^15`, well inside signed 64-bit integers.

This table names each term in the closed form.

| Term | Meaning |
| :--- | :--- |
| `E[k][j]` | Eulerian number for row `k` and column `j`, with `E[1][0] = 1` |
| `evenSum` | `sum E[k][j] * \|r\|^j` over even `j` |
| `oddSum` | `sum E[k][j] * \|r\|^j` over odd `j` |
| `modulus` | `\|r - 1\|`, bounded by `1001` |
| `remExp` | Exponent of a prime factor of `modulus` left in the denominator |

The formula keeps the largest numerator under 175 digits and the denominator under 154 digits.

Take `k = 2, r = 9` (`Label:` in the sample):
- Row 2 is `E[2] = [1, 1]`, with `absRatio = 9` and `modulus = 8 = 2^3`.
- `evenSum = 1` and `oddSum = 1 * 9 = 9`, giving `numFirst = 9 * (1 + 9) = 90`.
- Prime `p = 2 <= 2` starts with `remExp = 3 * 3 = 9` copies in `denominator`.
- One division reduces `90` to `45` and `remExp` to `8`, yielding `45 / 256`.

Take `k = 3, r = -2`:
- Row 3 is `E[3] = [1, 4, 1]`, with `absRatio = 2` and `modulus = 3`.
- `evenSum = 1 * 4 + 1 = 5` and `oddSum = 4 * 2 = 8`.
- Because `evenSum < oddSum` and `k` is odd, `isNegative` flips to `false` and `numFirst = 2 * (8 - 5) = 6`.
- Prime `p = 3 <= 3` starts with `remExp = 4`, divides `6` down to `2`, and leaves `2 / 27`.

## Code

Eulerian triangle precomputation fills rows `1..50` once using the standard recurrence.

```nim
proc initEulerTable() =
  eulerTable[1][0].limbs[0] = 1'i32
  eulerTable[1][0].length = 1
  for row in 2 .. MaxPower:
    for col in 0 ..< row:
      var carry = 0'i64
      var maxLen = 0
      if col < row - 1 and eulerTable[row - 1][col].length > maxLen:
        maxLen = eulerTable[row - 1][col].length
      if col > 0 and eulerTable[row - 1][col - 1].length > maxLen:
        maxLen = eulerTable[row - 1][col - 1].length
      let leftMult = int64(col + 1)
      let rightMult = int64(row - col)
      var outLen = 0
      for idx in 0 ..< maxLen:
        var total = carry
        if col < row - 1 and idx < eulerTable[row - 1][col].length:
          total += leftMult * int64(eulerTable[row - 1][col].limbs[idx])
        if col > 0 and idx < eulerTable[row - 1][col - 1].length:
          total += rightMult * int64(eulerTable[row - 1][col - 1].limbs[idx])
        let quot = total div LimbBase
        eulerTable[row][col].limbs[idx] = int32(total - quot * LimbBase)
        carry = quot
        outLen = idx + 1
      while carry > 0'i64:
        let quot = carry div LimbBase
        eulerTable[row][col].limbs[outLen] = int32(carry - quot * LimbBase)
        carry = quot
        inc outLen
      eulerTable[row][col].length = outLen
```

- `leftMult` and `rightMult` are at most `50`, so `total` stays far below `int64` overflow.
- `EulerLimbs = 8` holds the maximum Eulerian entry (64 decimal digits).
- Total cost is `O(K^2 * EulerLimbs)` once at startup.

Exact trial division checks one small prime factor at a time and skips the writeback when the remainder is nonzero.

```nim
proc tryDivSmall(src: BigNum; divisor: int64; dest: var BigNum): bool =
  if src.length == 0:
    dest.length = 0
    return true
  if divisor == 2'i64 and (src.limbs[0] and 1'i32) != 0'i32:
    return false
  if divisor == 5'i64 and (src.limbs[0] mod 5'i32) != 0'i32:
    return false
  var rem = 0'i64
  var idx = src.length - 1
  while idx >= 0:
    let cur = rem * LimbBase + int64(src.limbs[idx])
    let quot = cur div divisor
    rem = cur - quot * divisor
    dest.limbs[idx] = int32(quot)
    dec idx
  if rem != 0'i64:
    return false
  var outLen = src.length
  while outLen > 0 and dest.limbs[outLen - 1] == 0'i32:
    dec outLen
  dest.length = outLen
  result = true
```

- Fast parity and mod-5 checks reject odd or non-multiple-of-5 numerators in one step because `2` and `5` divide `10^9`.
- Writing into `dest` leaves `src` intact when `rem != 0`.
- Each call scans at most `BigLimbs` (`28`) limbs.

Label streaming copies arbitrarily long label tokens directly from the 256 KiB input buffer to the 256 KiB output buffer.

```nim
proc streamLabelAndSpace(): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  while true:
    if outputPos >= OutputBufSize:
      flushOutput()
    outputBuf[outputPos] = ch
    inc outputPos
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
    if ch <= ' ':
      break
  if outputPos + 1 + FractionMargin >= OutputBufSize:
    flushOutput()
  outputBuf[outputPos] = ' '
  inc outputPos
  result = true
```

- Skipping `ch <= ' '` handles blank lines, tabs, and CRLF line endings.
- Flushing inside the loop supports labels longer than `OutputBufSize` with constant memory.
- Checking `FractionMargin` (`400`) guarantees space for the following fraction and newline.

Per-query evaluation uses Horner's method in base `absRatio^2`, reconciles the sign, cancels primes `p <= k`, and batches denominator multiplications.

```nim
  let absRatio = if ratio < 0: -ratio else: ratio
  let absRatioSq = int64(absRatio) * int64(absRatio)
  setZero(evenSum)
  setZero(oddSum)
  var termIdx = power - 1
  while termIdx >= 0:
    if (termIdx and 1) == 0:
      mulAddEuler(evenSum, absRatioSq, eulerTable[power][termIdx])
    else:
      mulAddEuler(oddSum, absRatioSq, eulerTable[power][termIdx])
    dec termIdx
  mulSmall(oddSum, int64(absRatio))

  var isNegative = false
  if ratio > 0:
    addBig(evenSum, oddSum, numFirst)
  else:
    let cmp = compareBig(evenSum, oddSum)
    if cmp == 0:
      setZero(numFirst)
    elif cmp > 0:
      subBig(evenSum, oddSum, numFirst)
      isNegative = (power and 1) == 1
    else:
      subBig(oddSum, evenSum, numFirst)
      isNegative = (power and 1) == 0

  var useFirst = true
  if numFirst.length == 0:
    isNegative = false
    setOne(denominator)
  else:
    mulSmall(numFirst, int64(absRatio))
    let modulus = if ratio < 0: 1 - ratio else: ratio - 1
    setOne(denominator)
    var batch = 1'i64
    let fCount = factorCount[modulus]
    for fIdx in 0 ..< fCount:
      let prime = factorPrime[modulus][fIdx]
      let prime64 = int64(prime)
      var remExp = factorExp[modulus][fIdx] * (power + 1)
      if prime <= power:
        while remExp > 0:
          if useFirst:
            if not tryDivSmall(numFirst, prime64, numSecond):
              break
            useFirst = false
          else:
            if not tryDivSmall(numSecond, prime64, numFirst):
              break
            useFirst = true
          dec remExp
      while remExp > 0:
        if batch * prime64 > LimbBase:
          mulSmall(denominator, batch)
          batch = 1'i64
        batch *= prime64
        dec remExp
    if batch > 1'i64:
      mulSmall(denominator, batch)
```

- `termIdx` steps down from `power - 1` so `oddSum` holds powers `0, 2, ...` before multiplying by `absRatio`.
- `useFirst` ping-pongs between `numFirst` and `numSecond` to avoid copying big integers on every exact division.
- Batching prime powers up to `LimbBase` shrinks the number of denominator multiply passes.

## Complexity

Let `K` be the maximum exponent (`50`), `R` the maximum `|r|` (`1000`), and `L` the maximum limb count (`<= 20` active limbs in base `10^9`). This table summarizes each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Precompute Eulerian triangle | `O(K^2 * L_E)` | `O(K^2 * L_E)` (`~82 KB`) |
| Precompute prime factors of `2..R+1` | `O(R * sqrt(R))` | `O(R)` |
| Evaluate one query | `O(K * L)` | `O(L)` scratch |
| Reduce by small primes `p <= K` | `O(K * L)` | `O(L)` scratch |
| Stream label and print fraction | `O(|S| + L)` | `O(1)` extra (fixed 256 KiB buffers) |
| Total | `O(K^2 * L_E + T * K * L + sum |S|)` | `O(K^2 * L_E + BufferSize)` |

Skipping primes `p > k` and avoiding big-integer GCD removes the quadratic division loop a generic rational library would run per query. Static global buffers keep memory flat under 1 MB.
