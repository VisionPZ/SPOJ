# BFIT — Best Fit (SPOJ)

https://www.spoj.com/problems/BFIT/

## Problem

Each test case gives a sequence of integers at positions 1 through N. You must find the straight line `f(t) = a * t + b` closest to those points in Euclidean distance (straight-line distance).

Input starts with `T`, the number of test cases. Each case gives `N` on one line and `N` integers `s1 ... sN` on the next line.

Output one line per case containing `a` and `b`, separated by a space, rounded to 4 decimal places.

The table lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `<= 1000` |
| Values per case `N` | `<= 10000` |
| Sequence values `s_t` | integers `< 10000` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source cap | 50000 bytes |

Even at maximum size, a single case holds 10000 integers and outputs one short line.

Sample input:

```text
3
3
1 1 1
3
1 2 3
3
1 3 1
```

Sample output:

```text
0.0000 1.0000
1.0000 0.0000
0.0000 1.6667
```

## Idea

Finding the best line works like balancing a ruler across pins on a board using only the pins' total weight and balance moment.

The program uses closed-form ordinary least squares (the exact line that minimizes squared vertical gaps) over two running sums. It reads every number once, updates `sumValues` and `sumWeighted`, and prints exact integer-rounded fractions in `O(1)` time per value.

A naive search tries candidate lines or stores every point for multiple passes, wasting both time and memory. One pass with exact 64-bit integer arithmetic finds the unique best line directly.

## Why It Works

1. Minimizing the square root of the sum of squared gaps equals minimizing the sum of squared gaps itself.
2. Setting both partial derivatives to zero yields two linear equations in `a` and `b`.
3. Positions are always `1` through `N`, so the index sums collapse to closed forms using `N` alone.
4. Eliminating the large determinant avoids signed 64-bit overflow and produces compact fractions for `a` and `b`.
5. Scaling the remainder by `10000` and rounding half-to-even (ties go to the even last digit) eliminates floating-point error and prevents `-0.0000`.
6. When `N = 1`, infinitely many lines hit the point with zero error, so the program picks `a = 0.0000` and `b = s1`.

The table defines every term in the reduced formulas.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `sumValues` | `sum(s_t)` | Sum of all sequence values |
| `sumWeighted` | `sum(t * s_t)` | Position-weighted sum of values |
| `slopeNumerator` | `12 * sumWeighted - 6 * (N + 1) * sumValues` | Numerator of slope `a` |
| `slopeDenominator` | `N * (N + 1) * (N - 1)` | Positive denominator of slope `a` |
| `interceptNumerator` | `(2 * N + 1) * sumValues - 3 * sumWeighted` | Numerator of intercept `b` |
| `interceptDenominator` | `N * (N - 1) / 2` | Positive denominator of intercept `b` |

Both numerators and denominators stay far below the 64-bit limit across all legal inputs.

Worked example for sample case 3 (`N = 3`, values `1, 3, 1`):

- `sumValues = 1 + 3 + 1 = 5`
- `sumWeighted = 1*1 + 2*3 + 3*1 = 10`
- `slopeNumerator = 12*10 - 6*4*5 = 0`
- `slopeDenominator = 3*4*2 = 24` -> `a = 0 / 24 = 0.0000`
- `interceptNumerator = 7*5 - 3*10 = 5`
- `interceptDenominator = 3*2 / 2 = 3` -> `b = 5 / 3 = 1.6667`

The formulas match the sample output byte for byte.

## Code

Compiler pragmas and constants configure fast checks-off code, buffered I/O sizes, ASCII digit codes, and fixed-point scaling.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  inputBufferSize = 1 shl 20
  outputFlushBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  minusSignCode = 45
  plusSignCode = 43
  scaleFactor = 10000'i64
```

The `1 shl 20` buffer keeps memory constant at 1 MiB. The `scaleFactor` constant turns fractions into 4-decimal integers.

Chunked reading and integer scanning pull signed 64-bit values directly from the byte buffer.

```nim
proc refillInput() =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  inputPos = 0
  if inputLen == 0:
    reachedEof = true

proc readNextInt64(hasValue: var bool): int64 =
  var negative = false
  var byteCode = 0
  while true:
    if inputPos >= inputLen:
      refillInput()
      if reachedEof:
        hasValue = false
        return 0
    byteCode = int(inputBuffer[inputPos])
    inc inputPos
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    if byteCode == minusSignCode:
      negative = true
      byteCode = firstDigitCode
      break
    if byteCode == plusSignCode:
      byteCode = firstDigitCode
      break
  var parsedValue = int64(byteCode - firstDigitCode)
  while true:
    if inputPos >= inputLen:
      refillInput()
      if reachedEof:
        break
    byteCode = int(inputBuffer[inputPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    inc inputPos
    parsedValue = parsedValue * 10'i64 + int64(byteCode - firstDigitCode)
  hasValue = true
  if negative:
    return -parsedValue
  return parsedValue
```

It skips blank lines, tabs, and carriage returns. It handles minus signs and tokens split across chunk boundaries.

Exact fixed-point formatting rounds `numerator / denominator` to 4 decimals without floating-point arithmetic.

```nim
proc appendRounded(outputBuffer: var string, numerator: int64, denominator: int64) =
  let isNegative = numerator < 0'i64
  let absNumerator = if isNegative: -numerator else: numerator
  var wholePart = absNumerator div denominator
  let remainder = absNumerator mod denominator
  let scaledRemainder = remainder * scaleFactor
  var fracPart = scaledRemainder div denominator
  let tieRemainder = scaledRemainder mod denominator
  let doubleTie = tieRemainder * 2'i64
  if doubleTie > denominator or (doubleTie == denominator and (fracPart and 1'i64) == 1'i64):
    inc fracPart
  if fracPart >= scaleFactor:
    fracPart = 0'i64
    inc wholePart
  if isNegative and (wholePart != 0'i64 or fracPart != 0'i64):
    outputBuffer.add '-'
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10'i64:
    outputBuffer.add "000"
  elif fracPart < 100'i64:
    outputBuffer.add "00"
  elif fracPart < 1000'i64:
    outputBuffer.add '0'
  outputBuffer.add $fracPart
```

Scaling only `remainder` prevents overflow before division. Checking `wholePart` and `fracPart` together blocks `-0.0000` output.

The main loop accumulates both sums per case, computes the reduced fractions, and flushes output in blocks.

```nim
proc solveAll() =
  var hasValue = false
  let caseCount = readNextInt64(hasValue)
  if not hasValue:
    return
  var outputBuffer = newStringOfCap(outputFlushBytes + 64)
  var caseIndex = 0'i64
  while caseIndex < caseCount:
    let sampleCount = readNextInt64(hasValue)
    if not hasValue:
      break
    if sampleCount <= 0'i64:
      outputBuffer.add "0.0000 0.0000\n"
    elif sampleCount == 1'i64:
      let singleValue = readNextInt64(hasValue)
      if not hasValue:
        break
      outputBuffer.add "0.0000 "
      outputBuffer.appendRounded(singleValue, 1'i64)
      outputBuffer.add '\n'
    else:
      var sumValues = 0'i64
      var sumWeighted = 0'i64
      var stepIndex = 1'i64
      while stepIndex <= sampleCount:
        let currentValue = readNextInt64(hasValue)
        if not hasValue:
          break
        sumValues += currentValue
        sumWeighted += stepIndex * currentValue
        inc stepIndex
      let slopeNumerator = 12'i64 * sumWeighted - 6'i64 * (sampleCount + 1'i64) * sumValues
      let slopeDenominator = sampleCount * (sampleCount + 1'i64) * (sampleCount - 1'i64)
      let interceptNumerator = (2'i64 * sampleCount + 1'i64) * sumValues - 3'i64 * sumWeighted
      let interceptDenominator = (sampleCount * (sampleCount - 1'i64)) div 2'i64
      outputBuffer.appendRounded(slopeNumerator, slopeDenominator)
      outputBuffer.add ' '
      outputBuffer.appendRounded(interceptNumerator, interceptDenominator)
      outputBuffer.add '\n'
    if outputBuffer.len >= outputFlushBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    inc caseIndex
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solveAll()
```

The loop runs `sampleCount` times and resets both sums every case. `outputBuffer` flushes only at block limits and program end.

## Complexity

Total work scales linearly with the number of input integers, and memory stays fixed regardless of input size.

The table breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and running sums | `O(sum N)` | `O(1)` (1 MiB buffer) |
| Closed-form slope and intercept | `O(T)` | `O(1)` |
| Fixed-point formatting and buffered write | `O(T)` | `O(1)` (256 KiB buffer) |
| Total | `O(sum N)` | `O(1)` |

The naive approach stores each case array and runs extra passes or searches, using `O(N)` extra memory and higher constant time.

A single streaming integer pass hits the optimal `O(sum N)` time bound with constant memory.
