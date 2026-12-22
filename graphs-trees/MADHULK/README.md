# MADHULK — Mad Hulk (SPOJ)

https://www.spoj.com/problems/MADHULK/

## Problem

A star-shaped tunnel network has `k` tunnels meeting at one center point.
Hulk starts at the outer end of the first tunnel and walks to the center, then repeats choosing a uniform random tunnel other than the one he exited, walking to its outer end and back.
Compute the expected path length until he visits the outer end of every tunnel at least once.

Input starts with an integer `n`, the number of test cases.
Each test case gives an integer `k`, followed by `k` space-separated tunnel lengths `a[0]` through `a[k-1]`.
Output one line per test case containing the expected path length `E`.

The table summarizes the input bounds and judge limits.

| Item | Limit |
|---|---|
| Test cases `n` | Not bounded in the statement |
| Tunnels `k` | `2 <= k <= 50` |
| Tunnel length `a[i]` | `1 <= a[i] <= 10^5` |
| Time limit | 2 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

These bounds allow a direct closed-form sum in 64-bit integer and floating-point arithmetic.

Sample input:

```
2
2 40 40
3 50 50 50
```

Sample output:

```
80.0
300.0
```

## Idea

Think of drawing cards from a deck without picking the card you held on the last turn.
Hulk already visited the first tunnel at the start, so he only needs to discover the remaining `k - 1` tunnels.
Every tunnel gets a fixed weight based only on `k`, giving an `O(k)` linear formula per test case.

A naive Markov-chain solver tracks every visited subset and last tunnel, which takes `O(k * 2^k)` states and blows up at `k = 50`.
Counting expected visits per tunnel collapses the entire random walk into one harmonic sum.

## Why It Works

1. Add an imaginary return walk from the last newly visited tunnel back to the center, then subtract its expected length.
2. Every non-starting tunnel is equally likely to be visited last, so the subtracted length is the average of `a[1..k-1]`.
3. Split the walk into stages by `r`, the count of unvisited tunnels left (`r` drops from `k - 1` down to `1`).
4. In stage `k - 1`, Hulk leaves tunnel `0` and always enters a fresh tunnel in one step with zero returns to tunnel `0`.
5. In each stage `r` from `k - 2` down to `1`, Hulk starts after exiting a visited non-zero tunnel.
6. The probability of hitting a fresh tunnel on any step is `r / (k - 1)`, so stage `r` averages `(k - 1) / r` steps.
7. Solving the two-state balance between exiting tunnel `0` and exiting another visited tunnel gives `(k - 1) / (r * k)` expected visits to tunnel `0` in stage `r`.
8. The remaining `((k - 1)^2) / (r * k)` steps in stage `r` split evenly across the `k - 1` non-zero tunnels.
9. Summing over all stages and multiplying each visit by `2` for the round trip yields the exact weight of every tunnel.

The table lists each term in the closed-form formula, where `H = 1/1 + 1/2 + ... + 1/(k-2)` and `H = 0` when `k = 2`.

| Term | Formula | Meaning |
|---|---|---|
| `sharedFactor` | `2 * ((k - 1) / k) * H` | Extra round-trip factor shared by all `k` tunnels |
| Weight of `a[0]` | `1 + sharedFactor` | Initial trip out of tunnel `0` plus expected returns |
| Weight of `a[i]` (`i >= 1`) | `1 / (k - 1) + sharedFactor` | First visit, expected returns, minus last-tunnel subtraction |
| Total `E` | `a[0] + sum(a[1..k-1]) / (k - 1) + sum(a[0..k-1]) * sharedFactor` | Combined expected path length |

Rearranging into `a[0]`, the average of `a[1..k-1]`, and the total length keeps each sum exact in `int64`.

The table traces two small inputs with exact fractions produced by the oracle.

| `k` | Tunnel lengths | `H` | `sharedFactor` | Weight of `a[0]` | Weight of `a[i]` | `E` |
|---|---|---|---|---|---|---|
| `3` | `10 20 30` | `1` | `4/3` | `7/3` | `11/6` | `115.0` |
| `4` | `10 20 30 40` | `3/2` | `9/4` | `13/4` | `31/12` | `265.0` |

Both rows match the exact Markov-chain linear system without any rounding loss.

### Rounding and Guards

The program builds `harmonicPrefix` by summing terms from largest index down to `1` so small fractions add first.
It formats each answer to 9 decimal places and trims trailing zeros while keeping at least one digit after the decimal point.
This keeps integer answers such as `80.0` exact and keeps fractional error well below `1e-9` relative across the entire bound.

## Code

Precompute harmonic prefixes once before reading cases.

```nim
var harmonicPrefix: array[maxTunnelCount + 1, float64]
for countIdx in 1..maxTunnelCount:
  var partialSum = 0.0
  for termIdx in countdown(countIdx, 1):
    partialSum += 1.0 / float64(termIdx)
  harmonicPrefix[countIdx] = partialSum
```

The outer loop runs `50` times (`maxTunnelCount = 50`).
Adding terms in reverse order avoids losing small fractions to larger partial sums.
Total startup cost is `O(K^2)` with `K = 50`, which is constant.

Read all input into one buffer and parse non-negative integers by index.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value
```

The scanner walks `inputData` once from `0` to `inputData.len`.
It skips blank lines, tabs, spaces, and carriage returns without allocating token strings.
All values in the statement are positive, so no sign branch is required.

Format each expected length cleanly and flush output in 256 KiB blocks.

```nim
proc formatExpected(value: float64): string =
  result = formatFloat(value, ffDecimal, outputDecimals)
  var endIndex = result.len - 1
  while endIndex > 0 and result[endIndex] == '0' and result[endIndex - 1] != '.':
    endIndex -= 1
  result.setLen(endIndex + 1)

proc appendLine(text: string) =
  outputBuffer.add text
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Stopping the trim loop at `result[endIndex - 1] != '.'` keeps `80.0` instead of `80.`.
Block writes keep peak output memory capped at `flushBlockBytes` (`262144` bytes).
Each line spends `O(1)` amortized work.

Evaluate the closed-form expectation for each test case.

```nim
let caseCount = int(nextInt(inputData, scanPos))
for caseIdx in 0..<caseCount:
  let tunnelCount = int(nextInt(inputData, scanPos))
  let firstTunnelLength = nextInt(inputData, scanPos)
  var otherTunnelsSum: int64 = 0
  for idx in 1..<tunnelCount:
    otherTunnelsSum += nextInt(inputData, scanPos)
  let otherCountFloat = float64(tunnelCount - 1)
  let sharedFactor = 2.0 * (otherCountFloat / float64(tunnelCount)) * harmonicPrefix[tunnelCount - 2]
  let firstLengthFloat = float64(firstTunnelLength)
  let otherSumFloat = float64(otherTunnelsSum)
  let totalLengthFloat = float64(firstTunnelLength + otherTunnelsSum)
  let expectedLength = firstLengthFloat + otherSumFloat / otherCountFloat + totalLengthFloat * sharedFactor
  appendLine(formatExpected(expectedLength))
```

The inner loop reads `tunnelCount - 1` remaining lengths because `firstTunnelLength` is read separately.
Summing `otherTunnelsSum` in `int64` prevents floating-point drift before applying `sharedFactor`.
Each test case runs in `O(k)` time with constant extra memory.

## Complexity

The table reports time and space for each phase, where `N` is the number of test cases, `k` is the tunnel count of a case, and `K = 50` is the maximum `k`.

| Phase | Time | Space |
|---|---|---|
| Harmonic table | `O(K^2)` | `O(K)` |
| Input scan and per-case sum | `O(sum k)` | `O(input bytes)` |
| Formula evaluation | `O(N)` | `O(1)` |
| Output buffering | `O(N)` | `O(flushBlockBytes)` |
| Total | `O(K^2 + sum k)` | `O(input bytes)` |

A naive state-space Gaussian elimination over visited subsets needs `O((k * 2^k)^3)` time per test case, which is completely infeasible at `k = 50`.
With the closed-form formula, total runtime scales linearly with the input bytes.
