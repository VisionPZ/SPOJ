# PLAYSIGN — color the balls (SPOJ)

https://www.spoj.com/problems/PLAYSIGN/

## Problem

You and Dope alternate picking white balls and coloring each ball red or green until none remain. Each ball has a mass defined by a modular linear formula. You want to minimize the absolute difference between total red mass and total green mass, and Dope wants to maximize it. You move first.

Input starts with `T`, the number of test cases. Each case gives `N` on one line and `a b c` on the next line. Ball `i` (for `1 <= i <= N`) has mass `(a * i + b) mod c`. Output one line per case with the final absolute difference.

The table below lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T < 1000` |
| Balls `N` | `1 <= N < 10000` |
| Multiplier `a`, modulus `c` | `1 <= a, c < 1000` |
| Offset `b` | `0 <= b < 1000` |
| Time limit | `1 s` |
| Source limit | `50000 B` |

Every mass lies in `0..c-1`, so all answers fit inside `0..1996`.

Sample input:

```text
2
3
1 0 10
4
2 1 10
```

Sample output:

```text
2
10
```

## Idea

Think of a tug-of-war where you first drop the lightest weight, then both players fight over the heaviest weights left. A greedy rule picks the smallest ball first. It then alternates adding and subtracting remaining balls from largest to smallest.

Instead of sorting `N` balls, count each mass in a fixed array of size `c` using the sequence period. One pass from `c - 1` down to `0` cancels every pair of equal masses and adds or subtracts only odd counts. This cuts work per case from `O(N log N)` sorting to `O(c)` counting, which stays well under the time limit across 999 cases.

## Why It Works

Four facts turn the game simulation into a single reverse scan over residue counts:

1. **First move takes the minimum mass.** At balance `0`, every ball gives the same immediate magnitude equal to its mass. Minimizing selects the smallest ball `m_0` and sets `balance = m_0 >= 0`.
2. **Remaining turns always pick the largest left.** By induction, before Dope moves, `balance >= 0`, so adding the largest remaining mass maximizes magnitude. Before you move, `balance` is at least every remaining mass, so subtracting the largest remaining mass minimizes magnitude and keeps `balance >= 0`.
3. **The mass sequence repeats with period `p = c / gcd(a mod c, c)`.** Each full cycle visits the same `p` residues once. Each residue in the first `N mod p` positions appears `floor(N / p) + 1` times, and the rest appear `floor(N / p)` times.
4. **Equal masses cancel in pairs.** Identical masses sit together in sorted order, so one adds and the next subtracts. Only odd counts change balance and flip sign.

The formula table maps each step of the algorithm to its closed expression.

| Step | Expression | Effect |
| :--- | :--- | :--- |
| Period | `p = c / gcd(a mod c, c)` | Number of distinct masses generated in order |
| Full cycles | `q = N div p`, `r = N mod p` | Adds `q + 1` for steps `1..r` and `q` otherwise |
| First move | `balance = min mass`; `freqCount[min] -= 1` | Places the lightest ball first |
| Pair cancellation | `(freqCount[v] and 1) != 0` | Keeps only odd counts and flips `takePositive` |
| Upper bound | `balance <= 2 * (c - 1)` | Telescoping pairs bound all answers to `0..1996` |

Telescoping pairs cancel all interior terms and prove every answer is nonnegative and at most `1996`.

Worked example for `N = 4, a = 2, b = 1, c = 10` (second sample case):

- `stepVal = 2`, `gcd(2, 10) = 2`, `periodLen = 5`, `fullCycles = 0`, `extraCount = 4`.
- Steps `1..4` produce masses `3, 5, 7, 9`, each with count `1`.
- First move takes the smallest mass `3`: `balance = 3`, `freqCount[3] = 0`.
- Reverse scan visits `9` (`+9` -> `12`), `7` (`-7` -> `5`), and `5` (`+5` -> `10`).
- Final output is `10`.

## Code

Each block below comes verbatim from `solution.nim`.

Fixed constants and the reusable residue counter avoid per-case allocation:

```nim
const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  maxModulus = 1005

var freqCount: array[maxModulus, int]
```

`maxModulus` covers every legal `c < 1000`. The static array stays outside the test loop.

The hand scanner reads non-negative integers directly from the input buffer:

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitCode)
    scanPos = scanPos + 1
  result = value
```

Skipping all non-digit bytes handles blank lines, tabs, CRLF endings, and trailing spaces. It runs in `O(input bytes)` with zero token allocations.

Euclidean GCD computes the sequence period length:

```nim
proc computeGcd(firstVal, secondVal: int): int =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainderVal = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainderVal
  result = leftVal
```

This loop takes at most `O(log c)` iterations and handles `leftVal >= rightVal` or `leftVal < rightVal`.

`solveCase` builds counts over one period, takes the minimum ball, and scans downward by parity:

```nim
proc solveCase(ballCount, mulFactor, offsetVal, modulus: int): int =
  for i in 0 ..< modulus:
    freqCount[i] = 0
  let stepVal = mulFactor mod modulus
  let commonDiv = if stepVal == 0: modulus else: computeGcd(stepVal, modulus)
  let periodLen = modulus div commonDiv
  let fullCycles = ballCount div periodLen
  let extraCount = ballCount mod periodLen
  var currentMass = offsetVal mod modulus
  for i in 1 .. periodLen:
    currentMass = currentMass + stepVal
    if currentMass >= modulus:
      currentMass = currentMass - modulus
    let repeats = if i <= extraCount: fullCycles + 1 else: fullCycles
    freqCount[currentMass] = freqCount[currentMass] + repeats
  var balance = 0
  for i in 0 ..< modulus:
    if freqCount[i] > 0:
      balance = i
      freqCount[i] = freqCount[i] - 1
      break
  var takePositive = true
  for i in countdown(modulus - 1, 0):
    if (freqCount[i] and 1) != 0:
      if takePositive:
        balance = balance + i
      else:
        balance = balance - i
      takePositive = not takePositive
  result = balance
```

The `if stepVal == 0` guard prevents `gcd(0, c)` issues and yields period `1`. Subtracting `modulus` on wrap avoids division inside the loop. Cost per case is `O(modulus)`.

`main` loads stdin once, parses all cases, and flushes output in `256 KiB` chunks:

```nim
proc main() =
  var inputData = newStringOfCap(1 shl 16)
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add(lineBuf)
    inputData.add('\n')
  var scanPos = 0
  if inputData.len == 0:
    return
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for i in 0 ..< caseCount:
    let ballCount = nextInt(inputData, scanPos)
    let mulFactor = nextInt(inputData, scanPos)
    let offsetVal = nextInt(inputData, scanPos)
    let modulus = nextInt(inputData, scanPos)
    outputBuffer.add($solveCase(ballCount, mulFactor, offsetVal, modulus))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Empty input returns early. The final check flushes any remaining bytes after the loop ends.

## Complexity

The table below lists time and space for each phase and total across all `T` cases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Frequency fill per case | `O(periodLen)` (`<= c`) | `O(maxModulus)` |
| Minimum and parity scan per case | `O(c)` | `O(1)` extra |
| Output buffering | `O(T)` | `O(flushBlockBytes)` |
| Total | `O(T * c)` | `O(input bytes + maxModulus)` |

Direct generation and sorting takes `O(T * N log N)`, which is over 100 times more operations at the maximum bounds.

Total runtime is `O(T * c)` with fixed `O(c)` working memory.
