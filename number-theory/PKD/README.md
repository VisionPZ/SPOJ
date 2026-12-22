# PKD — Rating Hazard (SPOJ)

<https://www.spoj.com/problems/PKD/>

## Problem

A product receives 1-to-5 star ratings, and the site shows only their average, rounded to a fixed number of decimals. Given that rounded average, find the smallest number of ratings that could produce it.

Input is up to 2000 lines. Each line holds one average `v` as a decimal with 1 to 8 digits after the point, and `1 <= v <= 5`. A line with a negative number ends the input.

Output is one line per average, `Case k: T`, where `T` is the smallest count of ratings whose average rounds to `v` at the number of decimals shown.

| Item | Bound |
|---|---|
| Averages per file | up to 2000 |
| Average value | 1 to 5 |
| Decimals shown | 1 to 8 |
| Judge limit | 1.065 s, 1536 MB, 50000 B source |

The sample input:

```
1.15
4.56316411
4.56316
3.67
3.66
-1.00
```

The sample output:

```
Case 1: 13
Case 2: 847
Case 3: 190
Case 4: 3
Case 5: 29
```

The 8-decimal bound drives the design: a search that tries one voter count at a time can need 10^8 steps for a single line.

## Idea

A rounded average is a window, not a point. When `v` has `n` decimals, every true average `S/T` that rounds to `v` lies in a narrow strip around `v`, of width `10^-n`. The task becomes finding the fraction with the smallest denominator inside that strip, like finding the shortest ruler that lands in a marked band.

The program runs a Stern-Brocot search. Two fractions, left and right, bracket the strip. Their mediant (add numerators, add denominators) is the simplest fraction between them. If the mediant sits below the strip, the left bound moves up to it. If it sits at or above the top, the right bound moves down. Otherwise the mediant is the answer. Moves are batched: one division computes how many copies of a bound fit before crossing, so each average costs `O(log 10^n)` steps.

Trying `T = 1, 2, 3, ...` and testing each count for an integer sum is the naive way. It can take 10^8 tests per line.

A batched Stern-Brocot search finds the smallest denominator in a strip in a handful of steps.

## Why It Works

1. With `T` voters and integer star sum `S`, the average is `S/T`, and `S` ranges from `T` to `5T`.
2. For `v` between 1 and 5 and `T` at most `10^n`, every fraction in the strip already satisfies `T <= S <= 5T`. The star bounds never cut the answer.
3. Rounding `S/T` to `n` decimals gives `v` exactly when `S/T` lies in `[ (2V-1)/2m, (2V+1)/2m )`, with `m = 10^n` and `V = v*m`.
4. The Stern-Brocot tree lists every positive fraction once, and the mediant of two neighbors is the fraction with the smallest denominator strictly between them.
5. The search keeps the strip inside the open bracket `(left, right)`. Facts 3 and 4 together mean the first mediant inside the strip has the smallest denominator of any fraction in it.
6. Batching replaces `k` identical moves by the largest `k` that keeps the bracket valid, found from one linear inequality. The result is the same, only faster.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `m` | `10^n`, the decimal scale |
| `V` | average as an integer, `V = v * m` |
| `lower` | `(2V-1)/(2m)`, bottom of the strip |
| `upper` | `(2V+1)/(2m)`, top of the strip |
| `left`, `right` | bracketing fractions during the search |
| `mediant` | `(left + right)`, the simplest fraction between them |

The table names each quantity used in the proof.

A script-generated trace for two averages:

```
v = 3.66   (n = 2, m = 100, V = 366)
strip = [731/200, 733/200) = [3.655000, 3.665000)
T =  28 -> sums in [102.340000, 102.620000) : none
T =  29 -> sums in [105.995000, 106.285000) : 106
29 voters with sum 106 give 106/29 = 3.655172..., which rounds to 3.66
answer = 29

v = 1.15   (n = 2, m = 100, V = 115)
strip = [229/200, 231/200) = [1.145000, 1.155000)
T =  12 -> sums in [13.740000, 13.860000) : none
T =  13 -> sums in [14.885000, 15.015000) : 15
13 voters with sum 15 give 15/13 = 1.153846..., which rounds to 1.15
answer = 13
```

Both answers match the statement sample, and the trace shows why `T-1` fails: its sum window holds no integer.

## Code

**Input read.** The whole stream lands in one buffer, so parsing never waits on the terminal.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Each line is appended with its newline, which keeps the scanner's whitespace skip simple.

**Search, lower side.** When the mediant is below the strip, the left bound jumps forward.

```nim
    if middleNumerator * lowerDenominator < lowerNumerator * middleDenominator:
      let gapToLower = lowerNumerator * leftDenominator - leftNumerator * lowerDenominator
      let gapToRight = rightNumerator * lowerDenominator - lowerNumerator * rightDenominator
      var stepCount = (gapToLower - 1) div gapToRight
      if stepCount < 1:
        stepCount = 1
      leftNumerator += stepCount * rightNumerator
      leftDenominator += stepCount * rightDenominator
```

`stepCount` is the largest count that stays below `lower`. The `- 1` keeps the bound strictly under the strip edge.

**Search, upper side.** When the mediant is at or above the top, the right bound jumps back.

```nim
    elif middleNumerator * lowerDenominator >= upperNumerator * middleDenominator:
      let gapToUpper = rightNumerator * lowerDenominator - upperNumerator * rightDenominator
      let gapToLeft = upperNumerator * leftDenominator - leftNumerator * lowerDenominator
      var stepCount = gapToUpper div gapToLeft
      if stepCount < 1:
        stepCount = 1
      rightNumerator += stepCount * leftNumerator
      rightDenominator += stepCount * leftDenominator
```

The upper edge is exclusive, so the test uses `>=`. Both gaps are positive, which keeps the division safe.

**Answer and output.** The parsed decimals feed the search, and the result joins one buffer.

```nim
  let ratingValue = integerPart * fractionScale + fractionDigits
  let voters = simplestDenominator(2 * ratingValue - 1, 2 * fractionScale)
  inc caseSerial
  appendOutput("Case " & $caseSerial & ": " & $voters & "\n")
```

`ratingValue` is `V` and `fractionScale` is `m`, so the two arguments are exactly the strip endpoints scaled by two.

**Block flush.** Output leaves in large blocks instead of one write per line.

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write per 256 KiB caps memory and removes per-line stream overhead.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | `O(input bytes)` | `O(input bytes)` |
| Per average | `O(log 10^n)` batched steps | `O(1)` |
| Output | `O(output bytes)` | `O(block buffer)` |

The table shows that only the input buffer grows with the file.

| Measure | Big O |
|---|---|
| Time | `O(input bytes + lines * log 10^n)` |
| Space | `O(input bytes)` |

The naive voter-by-voter search is `O(answer)` per line, up to 10^8, which is why the batched search matters.
