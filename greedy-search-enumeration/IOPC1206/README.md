# IOPC1206 — Fair bases (SPOJ)

<https://www.spoj.com/problems/IOPC1206/>

## Problem

For a fixed integer `N`, write every number from `0` to `N-1` in base `K` with the same digit length, and score each digit by how often that digit appears in its own decimal position across the list. A base `K` is fair for `N` when every one of those `N` scores is equal. The task is to sum the number of fair bases over every integer in a range `[a, b]`.

Input starts with `T`. Each of the next `T` lines holds `a` and `b`. Output has one line per case with the summed fairness count.

| item | bound |
|---|---|
| cases `T` | up to 20 |
| endpoints `a`, `b` | 2 to 10^12, with `a <= b` |
| judge limit | 1000 ms, 1536 MB |

The statement sample is reproduced below.

```
2
4 8
20 30
```

```
9
27
```

## Idea

Count base-power pairs instead of inspecting integers one by one. That is like counting stack heights instead of every coin in the stack. For a base `K` and a power `e`, a fair contribution is a multiple `m * K^e` with `1 <= m < K`.

The program evaluates a prefix function `F(X)` for the two endpoints of each case. It sums, over every exponent `e`, how many multipliers `m` satisfy `m * (m+1)^e <= X`, and adds the number of bases between `m+1` and the integer `e`-th root of `X / m`. The `e = 1` loop runs to about `sqrt(X)`; higher powers contribute far fewer terms. Computing `F(b) - F(a-1)` answers a case, and repeated endpoints are cached. Checking each integer in the range would cost `O(b-a)`, which is unusable at 10^12.

The takeaway: aggregate over base powers, then subtract two prefixes.

## Why It Works

1. Write `N` in base `K` and let `e` be the last digit position of `N-1`.
2. If `K^e` divides `N`, every lower position holds a whole number of digit cycles, so each digit there appears equally often.
3. The top digits that occur all gain the same extra count, so every number has the same score.
4. If `K^e` does not divide `N`, some lower position favors small digits, and the scores differ.
5. Hence `K` is fair exactly when `N = m * K^e` with `e >= 1` and `1 <= m < K`.
6. For a fixed exponent and multiplier, the legal bases are `m+1` through `floor((X/m)^(1/e))`.

| term | meaning |
|---|---|
| `fairnessPrefix` | total fair-base count over integers from 2 to the limit |
| `integerRoot` | largest integer whose `e`-th power stays within a value |
| `powerLimited` | an early-stopping power that avoids overflow |
| `multiplier` | the coefficient `m` in `m * K^e` |
| `maximumBase` | largest legal base for one multiplier |

A script trace for `X = 8` gives the terms below.

| exponent `e` | multiplier `m` | legal bases | added |
|---|---|---|---|
| 1 | 1 | 2 to 8 | 7 |
| 1 | 2 | 3 to 4 | 2 |
| 2 | 1 | 2 to 2 | 1 |
| 3 | 1 | 2 to 2 | 1 |

The total is `F(8) = 11`. The same trace gives `F(3) = 2`, so the range `[4, 8]` has `11 - 2 = 9` fair bases, matching the sample.

## Code

**Input and buffered output.** All tokens are read once, and answers are flushed in blocks.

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
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner accepts endpoints up to 10^12 in a signed 64-bit value.

`appendOutput` flushes one block when the buffer reaches `flushBlockBytes`.

**Roots and powers.** A float estimate is corrected with exact multiplication, so no rounding error survives.

```nim
proc powerLimited(baseValue: int64, exponentCount: int, limitValue: int64): int64 =
  result = 1
  for exponentIndex in 1 .. exponentCount:
    result = result * baseValue
    if result > limitValue:
      return result

proc integerRoot(targetValue: int64, exponentCount: int): int64 =
  if exponentCount == 1:
    return targetValue
  var rootValue = int64(sqrt(float64(targetValue)))
  if exponentCount > 2:
    rootValue = int64(pow(float64(targetValue), 1.0 / float64(exponentCount)))
  while powerLimited(rootValue + 1, exponentCount, targetValue) <= targetValue:
    rootValue += 1
  while rootValue > 1 and powerLimited(rootValue, exponentCount, targetValue) > targetValue:
    rootValue -= 1
  return rootValue
```

`powerLimited` stops as soon as the product passes the limit, so no 64-bit overflow occurs.

`integerRoot` returns the exact floor of the `e`-th root after the two correction loops.

**Prefix count.** The outer loop walks exponents; the inner loop walks multipliers.

```nim
proc fairnessPrefix(limitValue: int64): int64 =
  if limitValue < 2:
    return 0
  var exponentCount = 1
  while true:
    var multiplier = 1'i64
    var foundMultiplier = false
    while true:
      let nextBase = multiplier + 1
      let quotient = limitValue div multiplier
      if powerLimited(nextBase, exponentCount, quotient) > quotient:
        break
      let maximumBase = integerRoot(quotient, exponentCount)
      if maximumBase > multiplier:
        result += maximumBase - multiplier
        foundMultiplier = true
      multiplier += 1
    if exponentCount > 1 and not foundMultiplier:
      break
    exponentCount += 1
```

The `e = 1` pass does the `sqrt(X)` work and dominates the run.

Higher exponents stop once no multiplier reaches a base of two.

**Cached case answers.** At most 40 distinct endpoints exist, so a linear cache is enough.

```nim
let caseCount = nextInt(inputData, scanPos)
var cachedLimits: array[64, int64]
var cachedValues: array[64, int64]
var cachedCount = 0
for caseIndex in 0 .. int(caseCount) - 1:
  let rangeStart = nextInt(inputData, scanPos)
  let rangeEnd = nextInt(inputData, scanPos)
  var upperValue = 0'i64
  var lowerValue = 0'i64
  var upperFound = false
  var lowerFound = false
  for cacheIndex in 0 .. cachedCount - 1:
    if cachedLimits[cacheIndex] == rangeEnd:
      upperValue = cachedValues[cacheIndex]
      upperFound = true
    if cachedLimits[cacheIndex] == rangeStart - 1:
      lowerValue = cachedValues[cacheIndex]
      lowerFound = true
  if not upperFound:
    upperValue = fairnessPrefix(rangeEnd)
    cachedLimits[cachedCount] = rangeEnd
    cachedValues[cachedCount] = upperValue
    cachedCount += 1
  if not lowerFound:
    lowerValue = fairnessPrefix(rangeStart - 1)
    cachedLimits[cachedCount] = rangeStart - 1
    cachedValues[cachedCount] = lowerValue
    cachedCount += 1
  let answer = upperValue - lowerValue
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The lower endpoint uses `a - 1` so the range includes `a`.

Repeated endpoints reuse one prefix value instead of recomputing it.

## Complexity

The `e = 1` pass dominates each distinct prefix.

| phase | time | space |
|---|---|---|
| input | one pass over `2T` endpoints | one input string |
| `e = 1` | about `sqrt(X)` multipliers | a few integers |
| `e >= 2` | at most `X^(1/3)` multipliers | a few integers |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | `O(T sqrt(b))` with at most `2T` cached prefixes |
| space | `O(1)` besides input and output |

Checking each integer and each base would cost `O(range * b)`, so the prefix aggregation is the decisive gain.
