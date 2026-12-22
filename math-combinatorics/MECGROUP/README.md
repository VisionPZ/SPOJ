# MECGROUP — project groups (SPOJ)

https://www.spoj.com/problems/MECGROUP/

## Problem

Each test case gives a class with `B` boys and `G` girls and asks for teams of `t` students. Every team must contain at least 4 boys and at least 1 girl, and we count all valid teams.

Input starts with an integer `n`, the number of test cases. Each test case contains three space-separated integers `B`, `G`, and `t`.

Output prints one integer per line giving the total number of valid teams for that test case.

The table below lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `n` | `1 <= n <= 20` |
| Boys `B` | `4 <= B <= 30` |
| Girls `G` | `1 <= G <= 30` |
| Team size `t` | `5 <= t <= B + G` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

These bounds keep every answer well inside signed 64-bit integers.

Sample input:

```
2
4 1 5
30 30 20
```

Sample output:

```
1
4191318957352590
```

## Idea

Think of building a team like dealing cards from two separate decks: one deck holds boys, and the other holds girls. Fix the count of boys dealt, then count how many ways the remaining slots take girls from the second deck.

We precompute a Pascal triangle (a table of binomial coefficients `C(r, c)`) up to 30 once at startup. Each query loops over every valid boy count `chosenBoys` and adds `C(boyCount, chosenBoys) * C(girlCount, groupSize - chosenBoys)`.

That takes at most 27 multiplications and additions per test case. Listing every subset of students directly would visit up to `2^60` teams and never finish. Splitting by boy count turns an exponential search into one tiny sum.

## Why It Works

1. Any valid team picks a unique boy count `chosenBoys` and fills the rest with `groupSize - chosenBoys` girls.
2. Boys and girls come from disjoint pools, so choices for one pool multiply choices for the other.
3. Four constraints bound `chosenBoys`: at least 4 boys, at most `boyCount` boys, at least 1 girl, and at most `girlCount` girls.
4. No two values of `chosenBoys` describe the same team, so summing their products counts every valid team once.
5. `C(30, 15)` equals `155,117,520`, and its square `24,061,445,010,950,400` fits easily in `int64`.
6. By Vandermonde's identity, the full sum never exceeds `C(60, 30) = 118,264,581,564,861,424`, far below the `int64` ceiling of `9.22 * 10^18`.

The table below defines each term in the counting formula.

| Term | Meaning |
| :--- | :--- |
| `boyCount` (`B`) | Total boys available in the class |
| `girlCount` (`G`) | Total girls available in the class |
| `groupSize` (`t`) | Required students on one team |
| `lowBoys` | `max(4, groupSize - girlCount)`, the smallest valid boy count |
| `highBoys` | `min(boyCount, groupSize - 1)`, the largest valid boy count |
| `binomial[r][c]` | Number of ways to pick `c` students from `r` students |

Clamping `lowBoys` and `highBoys` enforces both minimum counts and both pool sizes in one range.

Worked example with `B=6`, `G=3`, `t=6`: `lowBoys=max(4,6-3)=4` and `highBoys=min(6,6-1)=5`.

| `chosenBoys` | Girls (`6 - chosenBoys`) | Boy choices | Girl choices | Product |
| :--- | :--- | :--- | :--- | :--- |
| 4 | 2 | `C(6, 4) = 15` | `C(3, 2) = 3` | 45 |
| 5 | 1 | `C(6, 5) = 6` | `C(3, 1) = 3` | 18 |

Adding both products yields `45 + 18 = 63` valid teams.

## Code

Role: Constants and the global binomial table.

```nim
const
  maxPoolSize = 30
  minBoys = 4
  minGirls = 1
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

var binomial: array[maxPoolSize + 1, array[maxPoolSize + 1, int64]]
```

Fixed constants remove repeated literals and cap memory at a single 31-by-31 `int64` array.

Role: Build Pascal's triangle once before reading queries.

```nim
proc buildBinomialTable() =
  for row in 0..maxPoolSize:
    binomial[row][0] = 1
    binomial[row][row] = 1
    for col in 1..<row:
      binomial[row][col] = binomial[row - 1][col - 1] + binomial[row - 1][col]
```

Both loops cover `0 <= col <= row <= 30`, avoiding overflow and division. Computing the table once costs 465 additions total.

Role: Scan the next non-negative integer from the buffered input string.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

The first loop skips spaces, tabs, and blank lines without allocating token strings. Bounds checks on `scanPos` stop cleanly at the end of input, costing `O(digits)` per number.

Role: Count valid teams by summing over clamped boy counts.

```nim
proc countGroups(boyCount, girlCount, groupSize: int): int64 =
  var lowBoys = groupSize - girlCount
  if lowBoys < minBoys:
    lowBoys = minBoys
  var highBoys = groupSize - minGirls
  if highBoys > boyCount:
    highBoys = boyCount
  var ways: int64 = 0
  for chosenBoys in lowBoys..highBoys:
    ways += binomial[boyCount][chosenBoys] * binomial[girlCount][groupSize - chosenBoys]
  result = ways
```

The loop runs over `max(4, groupSize - girlCount) <= chosenBoys <= min(boyCount, groupSize - 1)`. Using `int64` for `ways` prevents 32-bit overflow when totals reach 18 digits.

Role: Read all input lines once, solve every query, and flush buffered output.

```nim
proc main() =
  buildBinomialTable()
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0..<caseCount:
    let boyCount = nextInt(inputData, scanPos)
    let girlCount = nextInt(inputData, scanPos)
    let groupSize = nextInt(inputData, scanPos)
    let ways = countGroups(boyCount, girlCount, groupSize)
    outputBuffer.add $ways
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Adding a space after each line prevents adjacent tokens from merging across line breaks. Block flushing caps output buffer growth and emits the final partial block once at exit.

## Complexity

Let `M = max(B, G) <= 30` and `n <= 20`. The table below shows time and space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Build binomial table | `O(M^2)` | `O(M^2)` |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Answer `n` queries | `O(n * min(B, G))` | `O(1)` |
| Buffer and write output | `O(output bytes)` | `O(min(output bytes, 256 KiB))` |
| Total | `O(M^2 + n * min(B, G) + IO)` | `O(M^2 + input bytes)` |

A brute-force subset enumeration takes `O(n * 2^(B + G))` time, which reaches `2^60` steps per case. With precomputed combinations, every query finishes in a few dozen integer operations.
