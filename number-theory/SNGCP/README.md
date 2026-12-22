# SNGCP — Count Primes (SPOJ)

https://www.spoj.com/problems/SNGCP/

## Problem

A non-negative integer `num` is magic when it equals both `n² + 2n` and `m² - 2m` for non-negative integers `n` and `m`. For each query, count the magic numbers in `[a, b]` that match one of five prime rules on `n` and `m`.

Input starts with `t`, the number of test cases. Each test case starts with `q`, the query count, followed by `2q` lines. Each query gives a rule code `c` on one line and the inclusive bounds `a b` on the next line.

The five rule codes are:
- `1`: `n` is the only prime.
- `2`: `m` is the only prime.
- `3`: `n` and `m` are both prime.
- `4`: `n` is prime.
- `5`: `m` is prime.

Output prints `Test Case :#i:` for each test case `i` starting at `1`. Then it prints `Query :#j: ans` for each query `j` starting at `1`.

This table lists the stated input bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `t` | `t < 1001` |
| Queries per case `q` | `q < 5001` |
| Rule code `c` | `1 <= c <= 5` |
| Range bounds `[a, b]` | `0 <= a <= b <= 10^6` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every valid query fits inside one million.

Sample input:

```text
2
3
1
5 20
2
1 30
3
10 18
2
4
1 10
5
1 10
```

Sample output:

```text
Test Case :#1:
Query :#1: 1
Query :#2: 1
Query :#3: 1
Test Case :#2:
Query :#1: 1
Query :#2: 1
```

## Idea

Every magic number sits one below a perfect square, like fence posts spaced at `root² - 1`. Only `1000` such numbers fit in `[0, 10^6]`, so we precompute their running totals (prefix sums) once. Each query then finds the first and last `root` in `[a, b]` using a lookup table and subtracts two numbers in `O(1)` time.

Checking every integer inside `[a, b]` per query scans up to `10^6` values each time. Mapping `[a, b]` to `root` indices turns each query into one table lookup and one subtraction.

## Why It Works

1. Rewrite both forms by completing the square: `num = (n + 1)² - 1 = (m - 1)² - 1`.
2. Since `n >= 0`, let `root = n + 1 >= 1`. The equation `(m - 1)² = root²` gives `m - 1 = root` or `m - 1 = -root`.
3. The second branch gives `m = 1 - root`, which is non-negative only when `root = 1` (`n = 0`, `m = 0`, `num = 0`).
4. The first branch gives `m = root + 1 = n + 2` for every `root >= 1`. For `num = 0`, `(n, m) = (0, 2)` is a valid pair with `m = 2` prime, so `0` counts in rules `2` and `5`.
5. For `num <= 10^6`, `root² <= 10^6 + 1`, so `1 <= root <= 1000`, `0 <= n <= 999`, and `2 <= m <= 1001`.
6. The range `a <= root² - 1 <= b` is equivalent to `a + 1 <= root² <= b + 1`.
7. Taking square roots gives `lowRoot = ceil(sqrt(a + 1))` and `highRoot = floor(sqrt(b + 1))`. If `highRoot < lowRoot`, the range holds zero magic numbers.

This table maps each symbol from the equation to the program variables.

| Math term | Role | Program name |
| --- | --- | --- |
| `root = n + 1` | Square root index in `1..1000` | `root` |
| `n = root - 1` | Non-negative value in `0..999` | `firstTerm` |
| `m = root + 1` | Non-negative value in `2..1001` | `secondTerm` |
| `floor(sqrt(x))` | Integer floor square root | `floorSqrtTable[x]` |
| `P[c][root]` | Count of matching magic numbers up to `root` | `prefixCounts[kind][root]` |

Each query converts `a` and `b` directly to `lowRoot` and `highRoot` without floating point.

The table below shows the first six magic numbers and their cumulative counts for all five rules (`P` marks a prime).

| `root` | `num = root² - 1` | `first = root - 1` | `second = root + 1` | `c1` | `c2` | `c3` | `c4` | `c5` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 (-) | 2 (P) | 0 | 1 | 0 | 0 | 1 |
| 2 | 3 | 1 (-) | 3 (P) | 0 | 2 | 0 | 0 | 2 |
| 3 | 8 | 2 (P) | 4 (-) | 1 | 2 | 0 | 1 | 2 |
| 4 | 15 | 3 (P) | 5 (P) | 1 | 2 | 1 | 2 | 3 |
| 5 | 24 | 4 (-) | 6 (-) | 1 | 2 | 1 | 2 | 3 |
| 6 | 35 | 5 (P) | 7 (P) | 1 | 2 | 2 | 3 | 4 |

For sample query `c = 2`, `[1, 30]`, `lowRoot = ceil(sqrt(2)) = 2` and `highRoot = floor(sqrt(31)) = 5`, so `c2[5] - c2[1] = 2 - 1 = 1`.

**Guard notes:** Every count is at most `168` (the number of primes up to `1001`), so each prefix entry fits in one byte (`uint8`). Queries with `lowBound > highBound` or `lowBound > 10^6` return `0`, and `highBound` is clamped to `10^6`.

## Code

Prime sieve and prefix table builder:
Marks primes up to `maxSecondTerm` (`1001`) with a sieve of Eratosthenes and accumulates `prefixCounts` for all five rules across `root = 1..1000`.

```nim
proc initTables() =
  for val in 2 .. maxSecondTerm:
    isPrime[val] = true
  var factor = 2
  while factor * factor <= maxSecondTerm:
    if isPrime[factor]:
      var multiple = factor * factor
      while multiple <= maxSecondTerm:
        isPrime[multiple] = false
        multiple += factor
    inc factor

  for root in 1 .. maxRoot:
    let firstTerm = root - 1
    let secondTerm = root + 1
    let firstPrime = isPrime[firstTerm]
    let secondPrime = isPrime[secondTerm]
    for kind in 1 .. caseCount:
      prefixCounts[kind][root] = prefixCounts[kind][root - 1]
    if firstPrime and not secondPrime:
      inc prefixCounts[1][root]
    elif not firstPrime and secondPrime:
      inc prefixCounts[2][root]
    elif firstPrime and secondPrime:
      inc prefixCounts[3][root]
    if firstPrime:
      inc prefixCounts[4][root]
    if secondPrime:
      inc prefixCounts[5][root]
```

Integer square root and digit formatting tables:
Sweeps `shifted` from `0` to `1_000_001` once to fill `floorSqrtTable` in linear time and precomputes decimal digits for `0..5000` to avoid division during output.

```nim
  var root = 0
  for shifted in 0 .. maxNum + 1:
    while (root + 1) * (root + 1) <= shifted:
      inc root
    floorSqrtTable[shifted] = uint16(root)

  for num in 0 .. maxQueryIndex:
    var rev: array[4, char]
    var count = 0
    var rem = num
    if rem == 0:
      rev[0] = '0'
      count = 1
    else:
      while rem > 0:
        let quot = rem div 10
        rev[count] = char(firstDigitCode + (rem - quot * 10))
        inc count
        rem = quot
    digitLens[num] = uint8(count)
    for pos in 0 ..< count:
      digitChars[num][pos] = rev[count - 1 - pos]
```

Bulk input scanner:
Refills `inputBuf` in `256 KiB` chunks and parses unsigned integers by index, skipping spaces, tabs, blank lines, and carriage returns.

```nim
proc readNextInt(parsed: var int): bool {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  parsed = acc
  return true
```

Buffered output writers:
Copies pre-formatted digits into `outputBuf` and flushes in `256 KiB` blocks whenever fewer than `64` bytes remain.

```nim
proc writeCaseHeader(caseIdx: int) {.inline.} =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendText(casePrefix)
  appendSmallInt(caseIdx)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeQueryAnswer(queryIdx: int; answer: int) {.inline.} =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendText(queryPrefix)
  appendSmallInt(queryIdx)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendSmallInt(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Main query loop:
Maps each `[lowBound, highBound]` range to `[lowRoot, highRoot]` using `floorSqrtTable`, adjusts `lowRoot` up when `lowRoot² < lowBound + 1`, and answers in constant time.

```nim
proc main() =
  initTables()
  var caseTotal = 0
  if not readNextInt(caseTotal):
    return
  for caseIdx in 1 .. caseTotal:
    var queryTotal = 0
    if not readNextInt(queryTotal):
      break
    writeCaseHeader(caseIdx)
    for queryIdx in 1 .. queryTotal:
      var kind = 0
      var lowBound = 0
      var highBound = 0
      discard readNextInt(kind)
      discard readNextInt(lowBound)
      discard readNextInt(highBound)
      var answer = 0
      if lowBound <= highBound and lowBound <= maxNum and kind >= 1 and kind <= caseCount:
        let clampedHigh = if highBound > maxNum: maxNum else: highBound
        let shiftedLow = lowBound + 1
        var lowRoot = int(floorSqrtTable[shiftedLow])
        if lowRoot * lowRoot < shiftedLow:
          inc lowRoot
        let highRoot = int(floorSqrtTable[clampedHigh + 1])
        if highRoot >= lowRoot:
          answer = int(prefixCounts[kind][highRoot]) - int(prefixCounts[kind][lowRoot - 1])
      writeQueryAnswer(queryIdx, answer)
  flushOutput()
```

## Complexity

Let `M = 10^6` be the largest bound, `R = floor(sqrt(M + 1)) = 1000`, and `Q` be the total number of queries across all test cases.

This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Prime sieve up to `R + 1` | `O(R log log R)` | `O(R)` |
| Prefix count tables | `O(R)` | `O(R)` |
| Floor square-root table | `O(M)` | `O(M)` |
| Digit formatting table | `O(maxQueryIndex)` | `O(maxQueryIndex)` |
| Input, queries, and output | `O(Q)` | `O(1)` buffers (`512 KiB`) |
| Total | `O(M + Q)` | `O(M)` |

Scanning every value inside `[a, b]` per query costs `O(Q * M)`, while precomputed roots and prefix sums reduce query time to `O(1)`.
