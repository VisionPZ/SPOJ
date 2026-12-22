# SIRNUMS — Sir Chirag and Magic Numbers (SPOJ)

https://www.spoj.com/problems/SIRNUMS/

## Problem

Find the smallest strictly positive integer with exactly `p` digits and no leading zeros such that moving its last digit to the front multiplies the number by `x`. Print `Impossible` when no such integer exists.

Input starts with `T`, the number of test cases. Each of the next `T` lines gives two integers `p` and `x`.

For each test case, print one line containing the `p`-digit answer or `Impossible`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `0 < T <= 50` |
| Digit count `p` | `0 < p <= 1000000` |
| Multiplier `x` | `0 < x < 10` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The full output can reach 50 million digits across 50 test cases.

Sample input:

```text
3
6 5
1 2
6 4
```

Sample output:

```text
142857
Impossible
102564
```

## Idea

The answer is always a repeating decimal cycle stamped end to end, like copying a short rubber stamp across a long strip of paper. Choosing the last digit `d` turns the rotation rule into one closed formula, `N = d * (10^p - 1) / (10x - 1)`. Testing `d` from `x` to `9` takes constant time, and long division generates one cycle of at most 58 digits.

Trying candidate `p`-digit numbers or building `10^p` with big integers wastes huge time and memory when `p` reaches 1,000,000. Repeating one short cycle fills the output buffer with memory copies in linear output time.

## Why It Works

1. Write the number as `N = 10 * A + d`, where `d` is the last digit (`0 <= d <= 9`) and `A` holds the first `p - 1` digits.
2. Moving `d` to the front yields `d * 10^(p - 1) + A`. Setting this equal to `x * (10 * A + d)` gives `d * (10^(p - 1) - x) = (10 * x - 1) * A`.
3. Substituting `A = (N - d) / 10` simplifies the identity to `N * (10 * x - 1) = d * (10^p - 1)`.
4. Let `denominator = 10 * x - 1`. An integer `N` exists for digit `d` if and only if `denominator` divides `d * (10^p - 1)`.
5. For `N` to stay below `10^p`, `d <= 9 <= denominator` always holds. For `N` to have no leading zero (`N >= 10^(p - 1)`), `d` must satisfy `d >= x`.
6. When `x = 5`, `denominator = 49`. Divisibility by `42` lets `d = 5` work, while multiples of `6` not divisible by `42` require `d = 7`. Checking `d` from `x` upward guarantees the smallest valid `N`.
7. Because `N = d * (10^p - 1) / denominator`, `N` equals the first `p` digits of the repeating fraction `d / denominator`. Since `gcd(10, denominator) = 1`, the remainder sequence returns to `d` after a period that divides `p`.

This table maps each formula term to its program variable.

| Term | Meaning | Program name |
| --- | --- | --- |
| `10 * x - 1` | Fixed divisor for multiplier `x` | `denominator` |
| `10^p mod denominator` | Modular power from binary exponentiation | `powMod` |
| `(10^p - 1) mod denominator` | Remainder tested against each candidate `d` | `diffMod` |
| Smallest valid `d` in `x..9` | Last digit of the minimum answer | `lastDigit` |
| Length of repeating block | Number of digits before remainder returns to `d` | `periodLen` |
| Digits of one cycle | Short pattern repeated to length `p` | `cycleBuf` |

Checking `d` in ascending order matches the smallest possible `N` directly.

This table walks through six representative inputs using the formula.

| `p` | `x` | `denominator` | `10^p mod denominator` | `diffMod` | `lastDigit` | Output |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `1` | `1` | `9` | `1` | `0` | `1` | `1` |
| `1` | `2` | `19` | `10` | `9` | none | `Impossible` |
| `6` | `4` | `39` | `1` | `0` | `4` | `102564` |
| `6` | `5` | `49` | `8` | `7` | `7` | `142857` |
| `12` | `5` | `49` | `15` | `14` | `7` | `142857142857` |
| `42` | `5` | `49` | `1` | `0` | `5` | `102040816326530612244897959183673469387755` |

One input can have more than one valid `d` when `49` divides `10^p - 1`, so picking `d = 5` beats `d = 7`.

This long-division trace generates the cycle for `p = 6`, `x = 5` with `lastDigit = 7` and `denominator = 49`.

| Step | `scaled = remainder * 10` | Digit (`scaled div 49`) | Next `remainder` (`scaled mod 49`) |
| ---: | ---: | ---: | ---: |
| `0` | `70` | `1` | `21` |
| `1` | `210` | `4` | `14` |
| `2` | `140` | `2` | `42` |
| `3` | `420` | `8` | `28` |
| `4` | `280` | `5` | `35` |
| `5` | `350` | `7` | `7` |

The remainder returns to `7` at step `5`, producing the 6-digit cycle `142857`.

## Code

Buffered input scanner:
Refills `inputBuf` with `readBuffer` and parses non-negative integers while skipping spaces, tabs, carriage returns, and blank lines.

```nim
proc readNextInt(): int {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  result = value
```

Modular exponentiation:
Computes `10^exponent mod modulus` in at most 20 loop steps using values at most `88 * 88 = 7744`.

```nim
proc powTenMod(exponent: int; modulus: int): int {.inline.} =
  var acc = 1
  var base = 10 mod modulus
  var remExp = exponent
  while remExp > 0:
    if (remExp and 1) != 0:
      acc = (acc * base) mod modulus
    base = (base * base) mod modulus
    remExp = remExp shr 1
  result = acc
```

Last-digit selector:
Computes `(10^digitCount - 1) mod denominator` and returns the smallest `candidate` in `multiplier..9` that clears the remainder.

```nim
proc findLastDigit(digitCount: int; multiplier: int; denominator: int): int {.inline.} =
  let powMod = powTenMod(digitCount, denominator)
  let diffMod = (powMod + denominator - 1) mod denominator
  for candidate in multiplier .. maxMultiplier:
    if (candidate * diffMod) mod denominator == 0:
      return candidate
  result = -1
```

Cycle builder:
Runs grade-school long division of `lastDigit / denominator` until `remainder` returns to `lastDigit`. The loop runs at most 58 times for valid inputs and stores ASCII digits in `cycleBuf`.

```nim
proc buildCycle(lastDigit: int; denominator: int): int {.inline.} =
  var remainder = lastDigit
  var periodLen = 0
  while true:
    let scaled = remainder * 10
    cycleBuf[periodLen] = char(firstDigitCode + (scaled div denominator))
    remainder = scaled mod denominator
    inc periodLen
    if remainder == lastDigit:
      break
  result = periodLen
```

Block output emitter:
Doubles `cycleBuf` inside `outputBuf` (`1 shl 18` bytes) to tile `digitCount` bytes with logarithmic `copyMem` calls. Large answers flush full cycle-aligned blocks directly, leaving the tail and newline buffered.

```nim
proc emitRepeatedCycle(digitCount: int; periodLen: int) =
  if digitCount + 1 > outputBufSize - outputPos:
    flushOutput()
  if digitCount + 1 <= outputBufSize:
    let basePos = outputPos
    copyMem(addr outputBuf[basePos], addr cycleBuf[0], periodLen)
    var copied = periodLen
    while copied < digitCount:
      let copySize = min(copied, digitCount - copied)
      copyMem(addr outputBuf[basePos + copied], addr outputBuf[basePos], copySize)
      copied += copySize
    outputBuf[basePos + digitCount] = '\n'
    outputPos = basePos + digitCount + 1
  else:
    let blockCap = (outputBufSize div periodLen) * periodLen
    copyMem(addr outputBuf[0], addr cycleBuf[0], periodLen)
    var copied = periodLen
    while copied < blockCap:
      let copySize = min(copied, blockCap - copied)
      copyMem(addr outputBuf[copied], addr outputBuf[0], copySize)
      copied += copySize
    var remaining = digitCount
    while remaining >= blockCap:
      discard writeBuffer(stdout, addr outputBuf[0], blockCap)
      remaining -= blockCap
    outputPos = remaining
    outputBuf[outputPos] = '\n'
    inc outputPos
```

## Complexity

This table summarizes the time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Read input stream | `O(input bytes)` | `O(1)` (`64 KiB` buffer) |
| Modular check per case | `O(log p)` | `O(1)` |
| Cycle construction per case | `O(denominator)` (at most 58 steps) | `O(1)` (`89 B` buffer) |
| Emit answer per case | `O(p)` (block memory copies) | `O(1)` (`256 KiB` buffer) |
| Total across `T` cases | `O(sum p + T log p)` | `O(1)` fixed buffers |

Every test case spends constant arithmetic work plus one buffered linear write proportional to its output length. A naive big-integer search over `p`-digit numbers runs in exponential time in `p`, whereas cycle tiling runs in `O(sum p)` time with fixed memory.
