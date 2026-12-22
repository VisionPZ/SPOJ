# JITU — Ji-Tu Problem (SPOJ)

Problem URL: https://www.spoj.com/problems/JITU/

## Problem

A farm holds `N` distinct kinds of animals, and each kind has a unique positive leg count. After each of `K` whistles, every animal with a leg on the floor lifts one leg.

Given the total standing legs before and after each whistle, decide whether the animal kinds and counts have zero, one, or multiple solutions.

Input gives `T`, then for each case two integers `N` and `K`, followed by `K + 1` integers `A0 ... AK`.

Output prints `Case #X:`, then `No Solution`, `Unique Solution`, or `Multiple Solutions`. For a unique answer, print `N` lines with `Li Ni` sorted by ascending leg count `Li`.

The table below lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Animal kinds `N` | `1 <= N <= 1000` |
| Whistles `K` | `1 <= K <= 1000` |
| Standing legs `Ai` | `0 <= Ai <= 10^4` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every input stays within these bounds, and leg counts are positive distinct integers with positive animal counts.

Sample input:

```text
3
2 3
14 9 6 3
2 2
8 5 3
3 2
20 13 8
```

Sample output:

```text
Case #1:
Unique Solution
1 2
4 3
Case #2:
No Solution
Case #3:
Multiple Solutions
```

## Idea

Subtracting consecutive counts peels off animals layer by layer, like taking one slice off every stack at once. Each drop `D[i] = A[i - 1] - A[i]` counts the animals with at least `i` legs.

Each second difference `C[i] = D[i] - D[i + 1]` counts animals with exactly `i` legs, for `1 <= i <= K - 1`. This leaves `m` unknown kinds with at least `K` legs, total count `S = D[K]`, and extra legs `R = A[K]`.

A closed-form check solves the remaining tail in `O(1)` time for every `m` except `m = 2`, which tests primality of `S` in `O(sqrt(S))`. Brute-force search over all leg counts and animal quantities grows exponentially with `N`, `K`, and `A0`.

That single pass turns the whole problem into simple subtraction plus a tiny case check.

## Why It Works

Each animal with `L` legs contributes `max(0, L - i)` legs after `i` whistles.

1. During whistle `i`, only animals with `L >= i` lift a leg. Therefore `D[i] = A[i - 1] - A[i]` equals the total number of animals with at least `i` legs.
2. Comparing whistle `i` and whistle `i + 1` leaves animals with `L = i`. Thus `C[i] = D[i] - D[i + 1]` is the exact count of the kind having `i` legs.
3. Because leg counts never go up and animal counts cannot be negative, any `D[K] < 0`, `A[K] < 0`, or `C[i] < 0` gives no solution.
4. For the remaining `m = N - c` kinds with `L >= K`, shift leg counts by `r = L - K >= 0`. Their counts sum to `S = D[K]`, and their weighted shifted legs sum to `R = A[K]`.
5. For `m = 0`, a solution exists only when `S = 0` and `R = 0`.
6. For `m = 1`, a unique solution exists only when `S >= 1` and `R mod S = 0`, placing all `S` animals at `K + R / S` legs.
7. For `m = 2`, write `q1 + q2 = S` and `r2 = r1 + d` (`d >= 1`). This yields `S * r1 + q2 * d = R` with `1 <= q2 <= S - 1`. If `R > S`, both `r1 = 0, q2 = 1` and `r1 = 1, q2 = 1` work, giving multiple solutions. If `1 <= R <= S`, then `r1 = 0` and each valid solution corresponds to a divisor `q2` of `R` in `[1, S - 1]`. Thus a unique solution occurs only when `R = 1`, or when `R = S` and `S` is prime.
8. For `m >= 3`, the smallest legal remainder sum is `Rmin = m * (m - 1) / 2` with `r = (0, 1, ..., m - 1)`. Setting `R = Rmin` forces all extra animals onto `r = 0`, giving a unique answer. Setting `R = Rmin + 1` with `S = m` forces `r = (0, 1, ..., m - 2, m)` with count `1` each, also unique. Every other legal pair `(S >= m, R > Rmin)` admits two distinct assignments, giving multiple solutions.

The table below summarizes every symbol used in the derivation.

| Symbol | Meaning |
| :--- | :--- |
| `D[i]` | `A[i - 1] - A[i]`, animals with at least `i` legs |
| `C[i]` | `D[i] - D[i + 1]`, animals with exactly `i` legs |
| `m` | Remaining unknown animal kinds with `L >= K` |
| `S` | `D[K]`, total animals among the `m` remaining kinds |
| `R` | `A[K]`, sum of `(L - K)` across those `S` animals |
| `Rmin` | `m * (m - 1) / 2`, lowest possible `R` for `m >= 3` |

Every case falls into one of these exact algebraic rows.

The table below walks through sample case 1 (`N = 2`, `K = 3`, `A = [14, 9, 6, 3]`).

| Step `i` | `A[i]` | `D[i]` | `C[i]` | Fixed kind |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `14` | `-` | `-` | `-` |
| `1` | `9` | `5` | `2` | `1` leg, count `2` |
| `2` | `6` | `3` | `0` | none |
| `3` | `3` | `3` | `-` | tail `S = 3`, `R = 3` |

One kind is fixed (`1` leg, count `2`), so `m = 2 - 1 = 1`. Dividing `R = 3` by `S = 3` places the remaining `3` animals at `3 + 1 = 4` legs.

Always consume all `K + 1` integers for a case even after `validInput` turns false, so the scanner stays aligned for later cases.

## Code

Fast input buffering and integer scanning. Reads all input lines once and parses non-negative integers without allocating tokens. Time is `O(bytes read)`.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

proc nextInt(buffer: string, scanPos: var int): int64 =
  let dataLength = buffer.len
  while scanPos < dataLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + int64(int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  return value
```

Exact primality check for the `m = 2, R = S` branch. Uses `divisor <= number div divisor` to avoid multiplication overflow. Runs in `O(sqrt(number))` time.

```nim
proc isPrime(number: int64): bool =
  if number < 2:
    return false
  if number == 2 or number == 3:
    return true
  if (number mod 2) == 0 or (number mod 3) == 0:
    return false
  var divisor: int64 = 5
  while divisor <= number div divisor:
    if (number mod divisor) == 0 or (number mod (divisor + 2)) == 0:
      return false
    divisor += 6
  return true
```

Block-buffered output flush. Writes once per `256 KiB` block to avoid per-line stream overhead. Amortized cost is `O(bytes written)`.

```nim
var outputBuffer = ""

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

First and second difference pass. Loops `whistleCount` times and records every positive fixed kind in ascending leg order. Keeps reading after invalid drops so the scanner stays synchronized.

```nim
  for step in 1'i64 .. whistleCount:
    let currentLegs = nextInt(inputData, scanPos)
    let currentDrop = previousLegs - currentLegs
    if currentLegs < 0 or currentDrop < 0:
      validInput = false
    if step >= 2:
      let exactCount = previousDrop - currentDrop
      if exactCount < 0:
        validInput = false
      elif validInput and exactCount > 0:
        knownLegs.add(step - 1)
        knownCounts.add(exactCount)
    previousLegs = currentLegs
    previousDrop = currentDrop
```

Tail classification for `m = 0, 1, 2, >= 3`. Appends any uniquely determined kinds directly after `knownLegs` in sorted order. Runs in `O(m)` time when emitting a unique answer and `O(sqrt(S))` at worst for `m = 2`.

```nim
  if validInput and remainingKinds >= 0 and remainingAnimals >= 0 and remainingLegs >= 0:
    if remainingKinds == 0:
      if remainingAnimals == 0 and remainingLegs == 0:
        status = 1
    elif remainingKinds == 1:
      if remainingAnimals >= 1 and (remainingLegs mod remainingAnimals) == 0:
        knownLegs.add(whistleCount + (remainingLegs div remainingAnimals))
        knownCounts.add(remainingAnimals)
        status = 1
    elif remainingKinds == 2:
      if remainingAnimals >= 2 and remainingLegs >= 1:
        if remainingLegs == 1:
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - 1)
          knownLegs.add(whistleCount + 1)
          knownCounts.add(1)
          status = 1
        elif remainingLegs == remainingAnimals and isPrime(remainingAnimals):
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - 1)
          knownLegs.add(whistleCount + remainingAnimals)
          knownCounts.add(1)
          status = 1
        else:
          status = 2
    else:
      let minimumLegs = remainingKinds * (remainingKinds - 1) div 2
      if remainingAnimals >= remainingKinds and remainingLegs >= minimumLegs:
        if remainingLegs == minimumLegs:
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - remainingKinds + 1)
          for offset in 1'i64 ..< remainingKinds:
            knownLegs.add(whistleCount + offset)
            knownCounts.add(1)
          status = 1
        elif remainingLegs == minimumLegs + 1 and remainingAnimals == remainingKinds:
          for offset in 0'i64 .. (remainingKinds - 2):
            knownLegs.add(whistleCount + offset)
            knownCounts.add(1)
          knownLegs.add(whistleCount + remainingKinds)
          knownCounts.add(1)
          status = 1
        else:
          status = 2
```

Buffered case output. Emits the verdict header and sorted pairs without extra sorting. Flushes after each full block and once at program end.

```nim
  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ":\n"
  if status == 0:
    outputBuffer.add "No Solution\n"
  elif status == 2:
    outputBuffer.add "Multiple Solutions\n"
  else:
    outputBuffer.add "Unique Solution\n"
    for idx in 0 ..< knownLegs.len:
      outputBuffer.add $knownLegs[idx]
      outputBuffer.add ' '
      outputBuffer.add $knownCounts[idx]
      outputBuffer.add '\n'
  flushIfFull()

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

## Complexity

The table below lists time and space per phase for one test case with `K` whistles, `N` kinds, and tail animal count `S`.

| Phase | Time | Extra Space |
| :--- | :--- | :--- |
| Input scan | `O(K)` | `O(total input)` |
| Difference pass | `O(K)` | `O(N)` |
| Tail check (`m = 2`) | `O(sqrt(S))` | `O(1)` |
| Tail check (other `m`) | `O(m)` | `O(m)` |
| Output formatting | `O(N)` | `O(1)` amortized |
| Total per case | `O(K + N + sqrt(S))` | `O(N)` |

Total time across `T` cases is `O(T * (K + N + sqrt(S)))`, and extra working memory is `O(N)` plus the input and output buffers.

Brute-force search scales exponentially in `N` and `A0`. This difference pass solves every case in linear time plus one square-root primality test.
