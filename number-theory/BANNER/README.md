# BANNER — Large banner (SPOJ)

<https://www.spoj.com/problems/BANNER/>

## Problem

A rectangular grid holds posts at every integer point from `(0, 0)` to `(M, N)`. Count unordered pairs of posts whose straight segment misses all other posts and has length in `[L, H]`, modulo `B`.

Input is one line with five space-separated integers `M`, `N`, `L`, `H`, and `B`. Output is one integer giving the valid banner count modulo `B`.

The bounds from the statement:

| Item | Bound |
|---|---|
| Field size `M`, `N` | `1 <= M, N <= 100,000` |
| Length range `L`, `H` | `1 <= L <= H <= 150,000` |
| Modulus `B` | `1 <= B <= 1,000,000,000` |
| Judge limit | `0.100s-1s`, `1536MB`, `50000B` |

The 100 ms floor drives the design because the grid has up to `10^10` pairs of dimensions.

The sample case:

```
2 2 1 3 100
```

```
28
```

## Idea

Checking every step pair `(dx, dy)` takes too long, like counting every tile on a floor one by one. Instead, Mobius inversion cancels pairs that share a common factor `d` in one pass per squarefree divisor `d`.

For each `d`, a single sweep walks the quarter-circle border and adds whole strips of column weights at once. The whole program runs in `O(min(M, N) log min(M, N))` time, avoiding `O(M * N)` pair checks.

## Why It Works

Four facts make the formula exact and fast.

1. A segment with step `(dx, dy)` avoids interior posts exactly when `gcd(dx, dy) = 1`.
2. Axis-aligned coprime steps have length `1`, adding `M*(N+1) + (M+1)*N` when `L = 1`.
3. Each coprime positive step `(dx, dy)` yields `2*(M+1-dx)*(N+1-dy)` diagonal banners.
4. Splitting `[L^2, H^2]` into `x^2 + y^2 <= H^2` minus `x^2 + y^2 <= L^2 - 1` keeps every distance test in exact integers.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `mobius[d]` | Mobius weight (`+1`, `-1`, or `0`) for divisor `d` |
| `step` | current squarefree divisor `d` scaling row and column steps |
| `quotient` | `sqLimit div (step * step)`, the squared radius after scaling by `d` |
| `fullRows` | top row count where every column up to `maxCol` stays inside the circle |
| `colSumDouble` | twice the sum of `(height + 1 - d * col)` over valid columns |
| `rowWeight` | `width + 1 - d * rowIndex`, the horizontal placement count |

Each formula turns a nested `y` sum into constant-time arithmetic on `int64` values.

A script-traced worked example from `gen.py`:

```
M=2 N=2 L=1 H=3 B=100
axis-aligned (L=1): 2*(2+1) + (2+1)*2 = 12
dx=1 dy=1 dist2=2 gcd=1 ways=8
dx=1 dy=2 dist2=5 gcd=1 ways=4
dx=2 dy=1 dist2=5 gcd=1 ways=4
dx=2 dy=2 dist2=8 gcd=2 ways=0
total = 12 + 8 + 4 + 4 = 28 (mod 100) = 28
```

Adding the `12` axis-aligned segments and `16` diagonal segments matches the sample output `28`.

## Code

**Mobius sieve.** Builds `mobius[1..maxLimit]` with a linear sieve.

```nim
proc buildMobius(maxLimit: int): seq[int8] =
  var mobius = newSeq[int8](maxLimit + 1)
  var isComposite = newSeq[bool](maxLimit + 1)
  var primes = newSeq[int](maxLimit + 1)
  var primeCount = 0
  mobius[1] = 1
  for candidate in 2..maxLimit:
    if not isComposite[candidate]:
      primes[primeCount] = candidate
      primeCount += 1
      mobius[candidate] = -1
    var primeIdx = 0
    while primeIdx < primeCount:
      let primeVal = primes[primeIdx]
      let product = candidate * primeVal
      if product > maxLimit:
        break
      isComposite[product] = true
      if candidate mod primeVal == 0:
        mobius[product] = 0
        break
      mobius[product] = -mobius[candidate]
      primeIdx += 1
  return mobius
```

Each composite stops at its smallest prime factor, so every integer gets touched once. Preallocating `primes` avoids repeated resizing and keeps the sieve linear in `maxLimit`.

**Integer square root.** Returns `floor(sqrt(value))` using exact integer Newton steps from an upper-bound guess.

```nim
proc intSqrt(value: int64, guess: int64): int64 =
  if value <= 0:
    return 0
  var root = guess
  if root <= 0:
    root = 1
  while true:
    let nextRoot = (root + value div root) shr 1
    if nextRoot >= root:
      return root
    root = nextRoot
```

Starting from `rootLimit` guarantees monotone descent without floating-point rounding. It returns the exact floor root for every `value` up to `150,000^2`.

**Quarter-circle count.** Sums weighted coprime pairs with `dx^2 + dy^2 <= sqLimit` modulo `modBase`.

```nim
proc countPairsUpTo(sqLimit: int64, maxRoot: int64, width: int64,
                    height: int64, modBase: int64,
                    mobius: seq[int8]): int64 =
  if sqLimit < 2:
    return 0
  let maxDivisor = min(width, min(height, maxRoot)).int
  let widthPlus = width + 1
  let doubleWidthPlus = 2 * widthPlus
  let doubleHeightPlus = 2 * (height + 1)
  var total: int64 = 0
  for divisor in 1..maxDivisor:
    let sign = mobius[divisor]
    if sign == 0:
      continue
    let step = int64(divisor)
    let quotient = sqLimit div (step * step)
    let rootLimit = maxRoot div step
    let maxRow = min(width div step, rootLimit)
    let maxCol = height div step
    var divisorSum: int64 = 0
    var startRow: int64 = 1
    var colLimit = maxCol
    let maxColSq = maxCol * maxCol
    if quotient > maxColSq:
      let fullRows = min(maxRow, intSqrt(quotient - maxColSq, rootLimit))
      if fullRows >= 1:
        let rowSumHalf = (fullRows * (doubleWidthPlus - step * (fullRows + 1))) shr 1
        let colSumDouble = maxCol * (doubleHeightPlus - step * (maxCol + 1))
        divisorSum = ((rowSumHalf mod modBase) * (colSumDouble mod modBase)) mod modBase
        startRow = fullRows + 1
    else:
      colLimit = rootLimit
    for rowIndex in startRow..maxRow:
      let remain = quotient - rowIndex * rowIndex
      while colLimit * colLimit > remain:
        colLimit -= 1
      if colLimit == 0:
        break
      let colSumDouble = colLimit * (doubleHeightPlus - step * (colLimit + 1))
      let rowWeight = widthPlus - step * rowIndex
      divisorSum += rowWeight * colSumDouble
      if divisorSum >= flushModThreshold:
        divisorSum = divisorSum mod modBase
    let reduced = divisorSum mod modBase
    if sign > 0:
      total += reduced
      if total >= modBase:
        total -= modBase
    else:
      total -= reduced
      if total < 0:
        total += modBase
  return total
```

`fullRows` handles the entire flat rectangle region in constant time, and `colLimit` only decreases across the curved arc. Delaying `mod modBase` until `divisorSum` reaches `8e18` prevents signed 64-bit overflow while avoiding division inside the inner loop.

**Range combination.** Swaps dimensions so `width <= height`, adds axis-aligned segments when `minLen = 1`, and subtracts the inner disk.

```nim
var width = nextInt(inputData, scanPos)
var height = nextInt(inputData, scanPos)
let minLen = nextInt(inputData, scanPos)
let maxLen = nextInt(inputData, scanPos)
let modBase = nextInt(inputData, scanPos)

if width > height:
  swap(width, height)

var answer: int64 = 0
if modBase > 1:
  if minLen == 1:
    let horizCount = (width mod modBase) * ((height + 1) mod modBase) mod modBase
    let vertCount = ((width + 1) mod modBase) * (height mod modBase) mod modBase
    answer = (horizCount + vertCount) mod modBase
  let maxDivisor = min(width, min(height, maxLen)).int
  if maxDivisor >= 1:
    let mobius = buildMobius(maxDivisor)
    let highCount = countPairsUpTo(maxLen * maxLen, maxLen, width, height,
                                   modBase, mobius)
    var lowCount: int64 = 0
    if minLen > 1:
      lowCount = countPairsUpTo(minLen * minLen - 1, minLen - 1, width, height,
                                modBase, mobius)
    var diagCount = highCount - lowCount
    if diagCount < 0:
      diagCount += modBase
    answer = (answer + diagCount) mod modBase
```

Using `minLen * minLen - 1` excludes pairs strictly shorter than `minLen` without dropping non-integer lengths between `minLen - 1` and `minLen`. Checking `modBase > 1` returns `0` immediately when `B = 1`.

**Buffered I/O.** Reads all input into `inputData`, scans positive integers by byte index, and flushes output in blocks.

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
    value = value * 10 + int64(data[pos]) - firstDigitValue
    pos += 1
  return value
```

Skipping non-digits handles extra spaces, tabs, blank lines, leading zeros, and CRLF line endings.

## Complexity

Let `D = min(M, N, H)` be the largest possible squarefree divisor.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Mobius sieve | `O(D)` | `O(D)` |
| Quarter-circle sweeps | `O(D log D)` | `O(1)` |
| Output | `O(output bytes)` | `O(output block)` |

The two quarter-circle sweeps dominate runtime, while the sieve holds the only arrays.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(min(M, N, H) log min(M, N, H))` |
| Space | `O(min(M, N, H))` |

Direct enumeration over every `(dx, dy)` pair takes `O(M * N)` time, so Mobius inversion reduces `10^10` pairs to about `10^6` steps.
