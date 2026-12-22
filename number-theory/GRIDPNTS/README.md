# GRIDPNTS — Grid points (speed variation) (SPOJ)

https://www.spoj.com/problems/GRIDPNTS/

## Problem

You have an integer grid from `(0, 0)` to `(n, n)` and a visible point `(x1, y1)` with `y1 > 0`. Find the next visible grid point `(x2, y2)` reached by rotating the ray from the origin clockwise by the smallest positive angle.

Input starts with `T`, the number of test cases. Each of the next `T` lines gives three integers `n`, `x1`, and `y1`. Output `x2` and `y2` separated by one space on each line.

This table lists the input bounds and judge limits.

| Parameter | Value |
| --- | --- |
| Test cases `T` | `1 <= T < 10000` |
| Grid bound `n` | `1 <= n <= 1000000` |
| Starting point | `0 <= x1 <= n`, `1 <= y1 <= n`, `gcd(x1, y1) = 1` |
| Output point | `0 <= x2 <= n`, `0 <= y2 <= n`, `gcd(x2, y2) = 1` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 bytes` |

Every input uses non-negative integers and a visible starting ray.

Sample input:

```
3
1 1 1
5 3 2
100 97 98
```

Sample output:

```
1 0
5 3
98 99
```

## Idea

Think of a clock hand sweeping clockwise across pegs on a square board until it hits the first peg. The next visible peg always forms a unit-area parallelogram with the current peg, so one modular inverse finds the whole family of candidates. Stepping that candidate forward as far as the grid allows gives the exact answer in `O(log n)` time per query.

Checking every lattice point in the square takes `O(n^2)` time per query, which is far too slow when `n = 1000000`. Computing the Farey neighbor (consecutive reduced fraction in order `n`) directly skips every peg except the winner.

## Why It Works

1. A visible point `(x, y)` satisfies `gcd(x, y) = 1`, so its ray corresponds to a reduced slope `y / x`.
2. Rotating clockwise decreases the angle and slope, so the next ray maximizes `y2 / x2` strictly below `y1 / x1`.
3. Two rays `(x1, y1)` and `(x2, y2)` with `x2 * y1 - x1 * y2 = 1` form a basis of all integer lattice points.
4. Any lattice point strictly between those two rays equals `a * (x1, y1) + b * (x2, y2)` with integers `a >= 1` and `b >= 1`.
5. No intermediate point fits inside the grid if and only if `x2 + x1 > n` or `y2 + y1 > n`.
6. Every solution to `x * y1 - x1 * y = 1` has the form `(baseX + k * x1, baseY + k * y1)` for integer `k`.
7. Increasing `k` increases `x2` and shrinks the slope gap `1 / (x1 * x2)`, so the largest legal `k` gives the smallest clockwise angle.
8. When `x1 = 0`, visibility forces `y1 = 1`, so the steepest ray with `x2 = 1` inside the grid is `(1, n)`.
9. When `x1 = 1`, the inverse modulo `1` is `0`, giving `baseX = 0` and `baseY = -1`, and the largest `k` satisfies `k >= 1` so `x2 >= 1` and `y2 >= 0`.
10. When `x1 >= 2`, `1 <= baseX < x1 <= n` and `0 <= baseY < y1 <= n`, so `k >= 0` holds and both output coordinates stay inside `[0, n]`.

This table maps each formula term to its meaning.

| Term | Formula | Meaning |
| --- | --- | --- |
| Determinant | `x2 * y1 - x1 * y2 = 1` | Unit-area clockwise neighbor condition |
| `baseX` | `y1^(-1) mod x1` in `[0, x1 - 1]` | Smallest non-negative `x` satisfying the determinant |
| `baseY` | `(baseX * y1 - 1) div x1` | Matching `y` for `baseX` |
| `stepLimitX` | `(n - baseX) div x1` | Largest step `k` keeping `x2 <= n` |
| `stepLimitY` | `(n - baseY) div y1` | Largest step `k` keeping `y2 <= n` |
| `stepCount` | `min(stepLimitX, stepLimitY)` | Largest step `k` keeping both coordinates in `[0, n]` |
| Answer | `(baseX + stepCount * x1, baseY + stepCount * y1)` | Next visible point clockwise |

Both numerators `n - baseX` and `n - baseY` are positive, so integer division always computes the exact floor.

Worked example for `n = 5`, `x1 = 3`, `y1 = 2`:

| Step | Calculation | Value |
| --- | --- | --- |
| Solve `baseX * 2 ≡ 1 (mod 3)` | `2 * 2 = 4 ≡ 1 (mod 3)` | `baseX = 2` |
| Compute `baseY` | `(2 * 2 - 1) div 3` | `baseY = 1` |
| Check bound on `x` | `(5 - 2) div 3` | `stepLimitX = 1` |
| Check bound on `y` | `(5 - 1) div 2` | `stepLimitY = 2` |
| Take smaller limit | `min(1, 2)` | `stepCount = 1` |
| Final point | `(2 + 1 * 3, 1 + 1 * 2)` | `(5, 3)` |

The point `(5, 3)` satisfies `5 * 2 - 3 * 3 = 1`, and `(5 + 3, 3 + 2) = (8, 5)` exceeds `n = 5`.

## Code

Pragmas and constants: disable runtime checks, enable speed flags, and name the flush threshold and ASCII digit bounds.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
```

- `flushBlockBytes` keeps output buffering at 256 KiB per write.
- `firstDigitValue` and `lastDigitValue` avoid magic ASCII codes inside the scanner.
- Cost: `O(1)` compile-time setup.

Bulk input reader: load all input lines into one flat string buffer before scanning tokens.

```nim
proc readAllInput(): string =
  var inputBuffer = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputBuffer.add currentLine
    inputBuffer.add ' '
  result = inputBuffer
```

- Appending a space after every line prevents numbers from merging across line breaks.
- One string buffer handles blank lines, tabs, CRLF endings, and missing final newlines cleanly.
- Cost: `O(B)` time and space for `B` input bytes.

Hand integer scanner: parse the next non-negative 64-bit integer without allocating token strings.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    scanPos += 1
  var parsedValue: int64 = 0
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + int64(byteValue - firstDigitValue)
    scanPos += 1
  result = parsedValue
```

- `scanPos` advances monotonically across `inputData`, skipping whitespace separators.
- All input values are non-negative, so no sign branch is needed.
- Cost: `O(d)` time for `d` digits scanned.

Modular inverse: run iterative extended GCD to compute `value^(-1) mod modulus` in `[0, modulus - 1]`.

```nim
proc modInverse(value: int64, modulus: int64): int64 =
  if modulus == 1:
    return 0
  var remainderOld = value mod modulus
  var remainderNew = modulus
  var coeffOld: int64 = 1
  var coeffNew: int64 = 0
  while remainderNew != 0:
    let quotient = remainderOld div remainderNew
    let nextRemainder = remainderOld - quotient * remainderNew
    remainderOld = remainderNew
    remainderNew = nextRemainder
    let nextCoeff = coeffOld - quotient * coeffNew
    coeffOld = coeffNew
    coeffNew = nextCoeff
  if coeffOld < 0:
    coeffOld += modulus
  result = coeffOld
```

- Returning `0` when `modulus == 1` prevents any division issue on `startX = 1`.
- The loop tracks only scalar variables, keeping stack usage constant and eliminating recursion.
- Cost: `O(log modulus)` iterations.

Clockwise neighbor solver: find the unit-determinant base solution and advance it to the grid boundary.

```nim
proc nextClockwisePoint(gridLimit: int64, startX: int64, startY: int64): tuple[nextX: int64, nextY: int64] =
  if startX == 0:
    return (1'i64, gridLimit)
  let baseX = modInverse(startY, startX)
  let baseY = (baseX * startY - 1) div startX
  let stepLimitX = (gridLimit - baseX) div startX
  let stepLimitY = (gridLimit - baseY) div startY
  let stepCount =
    if stepLimitX < stepLimitY:
      stepLimitX
    else:
      stepLimitY
  result = (baseX + stepCount * startX, baseY + stepCount * startY)
```

- The `startX == 0` branch returns `(1, gridLimit)` directly, avoiding modulo zero.
- `baseX * startY` stays at or below `10^12`, safely inside signed 64-bit integers.
- Cost: `O(log startX)` time and `O(1)` space.

Main driver: read input once, solve each query, and flush output in 256 KiB blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos)
  var outputBuffer = ""
  var caseIdx: int64 = 0
  while caseIdx < caseCount:
    let gridLimit = nextInt64(inputData, scanPos)
    let startX = nextInt64(inputData, scanPos)
    let startY = nextInt64(inputData, scanPos)
    let answer = nextClockwisePoint(gridLimit, startX, startY)
    outputBuffer.add $answer.nextX
    outputBuffer.add ' '
    outputBuffer.add $answer.nextY
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    caseIdx += 1
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

- `outputBuffer.setLen 0` reuses the allocated string memory on every flush.
- The final `if outputBuffer.len > 0` check writes the trailing partial block.
- Cost: `O(T log n)` compute plus linear I/O.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan input | `O(B)` | `O(B)` |
| Solve `T` queries | `O(T log n)` | `O(1)` |
| Buffer and flush output | `O(T)` | `O(1)` capped at 256 KiB |
| Total | `O(B + T log n)` | `O(B)` |

Here `B` is the input size in bytes, at most about `230 KB`. Each query needs at most about 30 extended-GCD steps, whereas scanning all lattice points takes `O(T * n^2)` time.
