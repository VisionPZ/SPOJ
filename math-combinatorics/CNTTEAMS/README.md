# CNTTEAMS — Counting the teams (SPOJ)

https://www.spoj.com/problems/CNTTEAMS/

## Problem

A teacher assigns each of `N` students a random target from `1` to `N` with no student picking themselves. In turn from `1` to `N`, each student's current group merges with the group holding that student's target. Find the expected number of final groups across all valid assignments.

The first line holds `T`, the number of queries. Each of the next `T` lines holds one integer `N`. For each `N`, print the expected team count with six digits after the decimal point.

The table lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Queries `T` | `T <= 100` |
| Students `N` | `2 <= N <= 10^12` |
| Output precision | `6` digits after the decimal point |
| Time limit | `4 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

All queries ask for a single number rounded to six decimal places.

Sample input:

```text
2
3
4
```

Sample output:

```text
1.000000
1.333333
```

## Idea

Think of each valid assignment (derangement, a permutation with no fixed point) as a ring of arrows linking every student to one target. Merging each student with their target turns every closed ring (cycle) into one team, so the answer equals the expected cycle count.

For `N <= 64`, the program adds the exact contribution of every cycle length using precomputed derangement ratios (counts divided by factorials). For `N > 64`, it computes the harmonic number via the Euler-Maclaurin series and adds a 21-term boundary correction in `O(1)` time. A naive simulation enumerates `D_N` derangements, which grows near `N! / e` and becomes impossible past tiny `N`.

## Why It Works

1. Every merge joins student `i` and target `p(i)`, so two students end in the same team if and only if they share a cycle.
2. Each `k`-cycle uses `k` chosen students in `(k - 1)!` cyclic orders, while the other `N - k` students form any derangement (`D_{N-k}`).
3. By linearity of expectation, summing `C(N, k) * (k - 1)! * D_{N-k} / D_N` over `k = 2..N` gives the exact expected team count.
4. For `m = N - k`, let `r_m = D_m / m! = sum_{j=0..m} (-1)^j / j!`. When `N > 64`, `r_N` equals `1 / e` within `1 / 65!`.
5. Splitting off `1 / k` gives `H_N - 1 + sum_{m=0..N-2} (e * r_m - 1) / (N - m)`. Terms past `m = 20` contribute below `10^-20`.
6. Computing `e * r_m - 1` from the alternating tail `-e * sum_{j=m+1..m+25} (-1)^j / j!` avoids cancellation errors near `e * r_m ≈ 1`.

The formula table summarizes each term used by the program.

| Symbol | Meaning |
| --- | --- |
| `D_m` | Number of derangements of `m` elements |
| `r_m` | Ratio `D_m / m!`, approaching `1 / e` |
| `H_N` | Harmonic sum `1 + 1/2 + ... + 1/N` |
| `c_m` | Boundary weight `e * r_m - 1` computed from the series tail |
| `eulerGamma` | Euler-Maclaurin constant `0.5772156649...` |

These five quantities reduce a sum of length `10^12` to at most `21` correction terms.

The worked example evaluates `N = 6` (`D_6 = 265`) term by term.

| Cycle length `k` | `D_{6-k}` | `C(6,k)*(k-1)!*D_{6-k}` | Contribution | Decimal |
| --- | --- | --- | --- | --- |
| `2` | `9` | `15 * 1 * 9 = 135` | `27 / 53` | `0.509434` |
| `3` | `2` | `20 * 2 * 2 = 80` | `16 / 53` | `0.301887` |
| `4` | `1` | `15 * 6 * 1 = 90` | `18 / 53` | `0.339623` |
| `5` | `0` | `6 * 24 * 0 = 0` | `0` | `0.000000` |
| `6` | `1` | `1 * 120 * 1 = 120` | `24 / 53` | `0.452830` |

Summing the column yields `85 / 53 = 1.603774`, and `N = 4` similarly sums `2/3 + 0 + 2/3 = 4/3 = 1.333333`.

Guard note: the program uses `int64` for `N` up to `10^12` and keeps `derangementRatio` and `tailCorrection` in `float64` so factorials never overflow.

## Code

Precompute exact small-`N` ratios and cancellation-free tail corrections once before reading queries.

```nim
proc buildTables(
    derangementRatio: var array[0..smallTableLimit, float64],
    tailCorrection: var array[0..correctionLimit, float64]
) =
  derangementRatio[0] = 1.0
  var signedInvFact = 1.0
  for termIdx in 1..smallTableLimit:
    signedInvFact = -signedInvFact / float64(termIdx)
    derangementRatio[termIdx] = derangementRatio[termIdx - 1] + signedInvFact
  for remCount in 0..correctionLimit:
    var startTerm = 1.0
    for factIdx in 1..remCount:
      startTerm = startTerm / float64(factIdx)
    if (remCount and 1) == 1:
      startTerm = -startTerm
    var tailSum = 0.0
    var currTerm = startTerm
    for stepIdx in (remCount + 1)..(remCount + tailDepth):
      currTerm = -currTerm / float64(stepIdx)
      tailSum = tailSum + currTerm
    tailCorrection[remCount] = -E * tailSum
```

The first loop fills `derangementRatio[0..64]` in `64` steps. The second loop fills `tailCorrection[0..20]` by summing `25` tail terms per index, avoiding catastrophic cancellation and factorial overflow.

Evaluate small queries directly from the ratio table and large queries with Euler-Maclaurin plus `21` boundary terms.

```nim
proc expectedTeamCount(
    studentCount: int64,
    derangementRatio: array[0..smallTableLimit, float64],
    tailCorrection: array[0..correctionLimit, float64]
): float64 =
  if studentCount <= smallTableLimit:
    let totalIndex = int(studentCount)
    let baseRatio = derangementRatio[totalIndex]
    var totalSum = 0.0
    for cycleLen in 2..totalIndex:
      let ratioTerm = derangementRatio[totalIndex - cycleLen] / baseRatio
      totalSum = totalSum + ratioTerm / float64(cycleLen)
    return totalSum
  let countFloat = float64(studentCount)
  let invCount = 1.0 / countFloat
  let invSquare = invCount * invCount
  var harmonicValue = ln(countFloat) + eulerGamma + 0.5 * invCount
  let highOrder = coeffSixth - invSquare * coeffEighth
  let midOrder = coeffFourth - invSquare * highOrder
  harmonicValue = harmonicValue - invSquare * (coeffSecond - invSquare * midOrder)
  var expectedValue = harmonicValue - 1.0
  for remCount in 0..correctionLimit:
    expectedValue = expectedValue + tailCorrection[remCount] / (countFloat - float64(remCount))
  result = expectedValue
```

When `studentCount <= 64`, `cycleLen` runs from `2` to `studentCount` for full precision. Above `64`, Horner's rule evaluates the `1/N^2` through `1/N^8` terms and the loop adds `tailCorrection[0..20]` in constant time.

Read all input into one string buffer and scan unsigned `int64` values by character code.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc(scanPos)
  var parsedValue: int64 = 0
  while scanPos < totalLen:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + int64(digitValue)
    inc(scanPos)
  result = parsedValue
```

This loop skips spaces, tabs, blank lines, and carriage returns without allocating tokens. It uses `int64` so values up to `10^12` never overflow `32`-bit integers.

Format answers into one reusable buffer and flush in `256 KiB` blocks.

```nim
proc solve() =
  var derangementRatio: array[0..smallTableLimit, float64]
  var tailCorrection: array[0..correctionLimit, float64]
  buildTables(derangementRatio, tailCorrection)
  let inputData = readInputBuffer()
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = ""
  for caseIndex in 0..<caseCount:
    let studentCount = nextInt64(inputData, scanPos)
    let expectedTeams = expectedTeamCount(studentCount, derangementRatio, tailCorrection)
    outputBuffer.add(formatFloat(expectedTeams, ffDecimal, decimalPlaces))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Tables build once before the query loop, and `setLen(0)` reuses `outputBuffer` without reallocation. The final check writes remaining bytes after the last query.

## Complexity

The table summarizes time and space cost for each phase and the full run.

| Phase | Time | Space |
| --- | --- | --- |
| Table setup | `O(1)` (`64` ratio terms, `21 * 25` tail terms) | `O(1)` (`86` floats) |
| Input scan | `O(B_in)` bytes read | `O(B_in)` |
| Per query | `O(1)` (at most `63` steps) | `O(1)` |
| Output buffer | `O(T)` lines written | `O(min(B_out, 256 KiB))` |
| Total | `O(T + B_in)` | `O(B_in + min(B_out, 256 KiB))` |

Fixed bounds keep every phase linear in the input size and constant per query.

By contrast, summing directly over `k = 2..N` takes `O(N)` per query (`10^12` steps), and enumerating derangements takes `O(N! * N)`.
