# AJOB — Ajob Subsequence (SPOJ)

https://www.spoj.com/problems/AJOB/

## Problem

A professor teaches `N` words with lengths `1` through `N`, where every word has distinct letters. Pick one word of length `L >= K` and form a subsequence of length `L - K`. Count the total number of distinct valid subsequences modulo a prime `p`.

Input starts with `T`, the number of test cases. Each case gives three space-separated integers: `N`, `K`, and prime `p`. Print one line per case containing the count modulo `p`.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| Word count `N` | `2 <= N <= 10^18` |
| Removed letters `K` | `0 < K < N` |
| Prime modulus `p` | `2 <= p <= 10^5` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Values of `N + 1` reach `10^18 + 1`, so all arithmetic uses 64-bit signed integers.

Sample input:

```text
8
2 1 2
2 1 5
5 3 13
5 2 3
6 5 11
7 6 3
6 5 7
6 5 5
```

Sample output:

```text
1
3
2
2
7
2
0
2
```

## Idea

The problem asks for a diagonal sum in Pascal's triangle. Like totaling a column of receipts into one line, it collapses to one binomial coefficient. By the hockey-stick identity, the total equals `C(N + 1, K + 1)`. Lucas' theorem then breaks that huge binomial coefficient into at most a few small base-`p` digits.

We cache factorials modulo `p` in a flat array and invert denominators with Fermat's little theorem. Each distinct prime costs `O(p)` time to extend the table, and each query adds `O(log_p N)` digit steps. Listing every word length from `K` to `N` takes `O(N)` time, which times out when `N` reaches `10^18`.

## Why It Works

1. Choosing a subsequence of length `L - K` from `L` distinct letters equals choosing which `K` letters to drop, giving `C(L, K)` ways.
2. When `L = K`, dropping all `K` letters leaves one empty subsequence, so `L = K` contributes `C(K, K) = 1`.
3. Different chosen words produce subsequences of different lengths `L - K`, so counts from different words never overlap.
4. Summing `C(L, K)` for `L = K .. N` gives `C(N + 1, K + 1)` by the hockey-stick identity.
5. Symmetry `C(top, choose) = C(top, top - choose)` lets us replace `choose` with the smaller side before looping.
6. Lucas' theorem states that for prime `p`, `C(top, choose) mod p` equals the product of `C(topDigit, chooseDigit) mod p` across base-`p` digits.
7. If any digit has `chooseDigit > topDigit`, its factor is `0` and the loop stops at once.
8. For `0 <= reducedChoose <= topDigit < p`, divide `fact[topDigit]` by `fact[reducedChoose] * fact[topDigit - reducedChoose]` modulo `p`. Invert the denominator with `denom^(p - 2) mod p`.
9. Squaring residues under `p <= 10^5` stays below `10^10`, which fits inside signed 64-bit arithmetic without overflow.

This table defines each term in the closed-form count.

| Term | Meaning |
| --- | --- |
| `wordCount` (`N`) | Largest word length taught by the professor |
| `dropCount` (`K`) | Letters dropped from the chosen word |
| `primeMod` (`p`) | Prime modulus between `2` and `99991` |
| `topValue` | `wordCount + 1`, upper index of the binomial coefficient |
| `chooseValue` | Smaller of `dropCount + 1` and `topValue - (dropCount + 1)` |
| `wayCount` | Running product of per-digit binomial values modulo `primeMod` |

The loop stops as soon as `chooseValue` reaches `0` because remaining digits multiply by `1`.

Worked trace for two sample cases:

```text
N = 5, K = 2, p = 3:
  Sum by word length: C(2, 0) + C(3, 1) + C(4, 2) + C(5, 3)
                    = 1 + 3 + 6 + 10 = 20
  Closed form: C(6, 3) = 20, 20 mod 3 = 2
  Base-3 digits of (6, 3): (0, 0) and (2, 1)
  Product: C(0, 0) * C(2, 1) mod 3 = 1 * 2 mod 3 = 2

N = 5, K = 3, p = 13:
  Sum by word length: C(3, 0) + C(4, 1) + C(5, 2)
                    = 1 + 4 + 10 = 15
  Closed form: C(6, 4) = 15, 15 mod 13 = 2
  Symmetry: chooseValue = min(4, 6 - 4) = 2
  Base-13 digits of (6, 2): (6, 2)
  Product: C(6, 2) mod 13 = 15 mod 13 = 2
```

## Code

Bulk input reads stdin into a 256 KiB buffer and parses non-negative 64-bit integers.

```nim
proc refillInput(): bool =
  inputCursor = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLength > 0

proc readNextByte(currentChar: var char): bool {.inline.} =
  if inputCursor >= inputLength:
    if not refillInput():
      return false
  currentChar = inputBuffer[inputCursor]
  inc inputCursor
  return true

proc readNextInt64(parsedValue: var int64): bool =
  var currentChar = '\0'
  while true:
    if not readNextByte(currentChar):
      return false
    if currentChar > ' ':
      break
  var accumulator = 0'i64
  while currentChar >= '0' and currentChar <= '9':
    accumulator = accumulator * 10'i64 + int64(int(currentChar) - firstDigitCode)
    if not readNextByte(currentChar):
      break
  parsedValue = accumulator
  return true
```

Skipping bytes `<= ' '` ignores blank lines, tabs, extra spaces, and Windows line endings. Breaking when `readNextByte` returns `false` preserves the final number at EOF without a trailing newline. Reading costs `O(input bytes)`.

Buffered output collects answers in a 256 KiB array and writes in blocks.

```nim
proc flushOutput() =
  if outputCursor > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputCursor)
    outputCursor = 0

proc writeAnswerLine(answerValue: int64) =
  if outputCursor + flushSafetyBytes > outputBufferSize:
    flushOutput()
  if answerValue == 0'i64:
    outputBuffer[outputCursor] = '0'
    inc outputCursor
  else:
    var digitStack: array[24, char]
    var digitCount = 0
    var remaining = answerValue
    while remaining > 0'i64:
      let quotient = remaining div 10'i64
      digitStack[digitCount] = char(firstDigitCode + int(remaining - quotient * 10'i64))
      inc digitCount
      remaining = quotient
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputCursor] = digitStack[digitCount]
      inc outputCursor
  outputBuffer[outputCursor] = '\n'
  inc outputCursor
```

`flushSafetyBytes` leaves room for the widest 64-bit integer plus its newline. Reversing digits from `digitStack` avoids per-line heap allocation and keeps output cost at `O(output bytes)`.

Modular exponentiation computes the multiplicative inverse modulo `primeMod`.

```nim
proc modPower(baseValue, exponentValue, primeMod: int64): int64 =
  var powerResult = 1'i64
  var baseFactor = baseValue mod primeMod
  var remainingExp = exponentValue
  while remainingExp > 0'i64:
    if (remainingExp and 1'i64) != 0'i64:
      powerResult = (powerResult * baseFactor) mod primeMod
    baseFactor = (baseFactor * baseFactor) mod primeMod
    remainingExp = remainingExp shr 1
  result = powerResult
```

Binary exponentiation runs at most 17 iterations for `primeMod <= 99991`. All products stay below `10^10` inside signed 64-bit integers.

Lazy factorial caching reuses the table across repeated primes and extends only to the needed `topDigit`.

```nim
proc ensureFactorials(targetLimit: int, primeMod: int64) =
  if cachedPrime != primeMod:
    cachedPrime = primeMod
    cachedLimit = 0
    factorialTable[0] = 1'i64
  if targetLimit > cachedLimit:
    var running = factorialTable[cachedLimit]
    for factorIdx in (cachedLimit + 1) .. targetLimit:
      running = (running * int64(factorIdx)) mod primeMod
      factorialTable[factorIdx] = running
    cachedLimit = targetLimit
```

Resetting `cachedLimit` to `0` whenever `cachedPrime` changes prevents stale residues from leaking between primes. Extending from `cachedLimit + 1` to `targetLimit` costs `O(p)` total per distinct prime.

`smallBinomialMod` handles one base-`p` digit pair and skips factorial work when `reducedChoose` is `0` or `1`.

```nim
proc smallBinomialMod(topDigit, chooseDigit: int, primeMod: int64): int64 =
  if chooseDigit > topDigit:
    return 0'i64
  var reducedChoose = chooseDigit
  if reducedChoose > topDigit - reducedChoose:
    reducedChoose = topDigit - reducedChoose
  if reducedChoose == 0:
    return 1'i64
  if reducedChoose == 1:
    return int64(topDigit)
  ensureFactorials(topDigit, primeMod)
  let denominator = (factorialTable[reducedChoose] * factorialTable[topDigit - reducedChoose]) mod primeMod
  result = (factorialTable[topDigit] * modPower(denominator, primeMod - 2'i64, primeMod)) mod primeMod
```

Returning early on `0` and `1` skips `factorialTable` for `p = 2` and `p = 3`. It also skips the table when `K = 1` or `K = N - 1`.

`countSubsequencesMod` applies the hockey-stick identity, symmetry, and Lucas' theorem.

```nim
proc countSubsequencesMod(wordCount, dropCount, primeMod: int64): int64 =
  var topValue = wordCount + 1'i64
  var chooseValue = dropCount + 1'i64
  if chooseValue > topValue:
    return 0'i64
  if chooseValue > topValue - chooseValue:
    chooseValue = topValue - chooseValue
  var wayCount = 1'i64
  while chooseValue > 0'i64:
    let topDigit = int(topValue mod primeMod)
    let chooseDigit = int(chooseValue mod primeMod)
    if chooseDigit > topDigit:
      return 0'i64
    let digitWays = smallBinomialMod(topDigit, chooseDigit, primeMod)
    wayCount = (wayCount * digitWays) mod primeMod
    if wayCount == 0'i64:
      return 0'i64
    topValue = topValue div primeMod
    chooseValue = chooseValue div primeMod
  result = wayCount
```

The loop executes at most `ceil(log_p(N + 1))` steps, which is at most 60 for `p = 2` and at most 4 for `p >= 31623`. Exiting on `chooseDigit > topDigit` avoids unnecessary divisions and factorials.

`main` streams all test cases and flushes the output buffer once at the end.

```nim
proc main() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  var wordCount = 0'i64
  var dropCount = 0'i64
  var primeMod = 0'i64
  for caseIdx in 0'i64 ..< caseCount:
    if not readNextInt64(wordCount):
      break
    if not readNextInt64(dropCount):
      break
    if not readNextInt64(primeMod):
      break
    writeAnswerLine(countSubsequencesMod(wordCount, dropCount, primeMod))
  flushOutput()

main()
```

Calling `flushOutput` after the loop guarantees every buffered answer reaches stdout.

## Complexity

Total work stays well under the limit because each distinct prime builds its factorial table at most once.

This table breaks down time and space by phase, where `D` is the number of distinct primes (`D <= T <= 100`) and `p_max <= 99991`.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(input bytes)` | `256 KiB` static buffer |
| Factorial cache | `O(D * p_max)` | `~800 KiB` static array |
| Lucas digit loop | `O(T * log_2(N))` | `O(1)` |
| Output buffer | `O(output bytes)` | `256 KiB` static buffer |
| Total | `O(D * p_max + T * log_2(N))` | `O(p_max)` (~1.3 MiB total) |

A direct sum over all lengths `K .. N` costs `O(T * N)` time, which fails as soon as `N` exceeds `10^7`. Reducing the sum to `C(N + 1, K + 1)` and applying Lucas' theorem keeps total runtime proportional to `D * p_max`.
