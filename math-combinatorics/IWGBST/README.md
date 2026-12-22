# IWGBST — GENIJALAC (SPOJ)

https://www.spoj.com/problems/IWGBST/

## Problem

A machine holds `N` cards labeled `1` to `N` in order. It prints the current card order, applies a fixed permutation, and repeats forever. Given rows `A` through `B` with the first `C` and last `D` columns torn off, count rows where every visible card matches its starting spot.

Input has two lines: line one gives `N`, `A`, `B`, `C`, and `D`. Line two gives a permutation where the `k`-th number names the old position copied into position `k`. Output prints one integer on one line.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Cards `N` | `1 <= N <= 500 000` |
| Row range `A`, `B` | `1 <= A <= B <= 10^12` |
| Torn columns `C`, `D` | `0 <= C, D <= N`, `C + D < N` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The visible slice spans positions `C + 1` through `N - D`, and row 1 precedes all shuffles.

Sample input:

```
4 1 5 0 1
1 3 4 2
```

Sample output:

```
2
```

## Idea

Think of the shuffle as a set of closed carousel rings painted on the floor. Every card returns to its starting spot after one full turn around its ring. All visible cards line up again at the exact multiples of the least common multiple (LCM) of the rings that touch the visible window.

Walk each unvisited ring touching `C+1..N-D` once and fold its length into a running LCM. Stop early when the LCM passes `B-1`, because no row after row 1 can match. Work per card is constant, because each card is visited at most once.

Simulating row by row fails because `B` reaches `10^12`. Finding ring lengths and dividing the range answers the question in one linear pass.

## Why It Works

1. Row `t` shows the cards after `r = t - 1` shuffles. Position `k` holds card `S^r(k)`, where `S` is the shuffle permutation.
2. A permutation splits into disjoint cycles (closed rings). Card `k` returns to position `k` exactly when the cycle length `L_k` divides `r`.
3. Every visible card matches at step `r` when every visible cycle length divides `r`. That holds when `L = lcm` of those lengths divides `r`.
4. A hidden card inside a cycle touching a visible position still affects that cycle's full length. We must walk the whole cycle, not only its visible members.
5. Guard multiplication with `growthFactor > maxShuffles div overallLcm`. If `L` exceeds `maxShuffles = B - 1`, only `r = 0` (row 1) matches.
6. Multiples of `L` in `[minShuffles, maxShuffles]` equal `maxShuffles div L + 1` when `minShuffles = 0`. Otherwise they equal `maxShuffles div L - (minShuffles - 1) div L`.

This table defines every term used in the counting formula.

| Term | Meaning |
| --- | --- |
| `leftVisible` | `cutLeftCount + 1`, first kept column |
| `rightVisible` | `cardCount - cutRightCount`, last kept column |
| `minShuffles` | `firstRow - 1`, shuffles before row `A` |
| `maxShuffles` | `lastRow - 1`, shuffles before row `B` |
| `overallLcm` | Running LCM of cycle lengths touching the visible slice |
| `growthFactor` | `cycleLength div gcd(overallLcm, cycleLength)` |

No multiplication runs past `maxShuffles`, so `overallLcm` stays safely inside 64-bit signed integers.

This worked example traces the sample (`N=4, A=1, B=5, C=0, D=1`, shuffle `[1,3,4,2]`).

```
row=1 shuffles=0 cards=[1, 2, 3, 4] visible=[1, 2, 3] match=yes
row=2 shuffles=1 cards=[1, 3, 4, 2] visible=[1, 3, 4] match=no
row=3 shuffles=2 cards=[1, 4, 2, 3] visible=[1, 4, 2] match=no
row=4 shuffles=3 cards=[1, 2, 3, 4] visible=[1, 2, 3] match=yes
row=5 shuffles=4 cards=[1, 3, 4, 2] visible=[1, 3, 4] match=no
```

Cycles are `(1)` with length 1 and `(2, 3, 4)` with length 3, so `overallLcm = lcm(1, 3) = 3`. Multiples of 3 in `[0, 4]` are 0 and 3, giving 2 matching rows.

## Code

Bulk input reader: reads all bytes from standard input into one growing buffer.

```nim
proc readAllStdin(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalBytes], readChunkBytes)
    if bytesRead == 0:
      break
    totalBytes += bytesRead
  inputBuffer.setLen(totalBytes)
  return inputBuffer
```

Doubling keeps total copy work linear in input size. It also handles missing trailing newlines and arbitrary line breaks without line-by-line reads.

Hand integer scanner: parses the next non-negative 64-bit integer directly by byte index.

```nim
proc readNextInt64(inputData: string, scanPos: var int, totalBytes: int): int64 =
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0'i64
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteVal - firstDigitValue)
    inc scanPos
  return parsedValue
```

It skips spaces, tabs, blank lines, and carriage returns with zero token allocations. Every problem input value is non-negative, so no sign branch is needed.

Greatest common divisor helper: uses iterative Euclidean remainders with `mod`.

```nim
proc computeGcd(leftValue, rightValue: int64): int64 =
  var firstVal = leftValue
  var secondVal = rightValue
  while secondVal != 0'i64:
    let remainderVal = firstVal mod secondVal
    firstVal = secondVal
    secondVal = remainderVal
  return firstVal
```

It finishes in logarithmic steps in the smaller argument. Iterative state avoids recursion depth overhead.

Cycle scan and overflow-safe LCM: walks every cycle touching `leftVisible .. rightVisible` once.

```nim
  for startPosition in leftVisible..rightVisible:
    if not visitedPosition[startPosition]:
      var currentPosition = startPosition
      var cycleLength: int64 = 0'i64
      while not visitedPosition[currentPosition]:
        visitedPosition[currentPosition] = true
        currentPosition = int(shuffleMap[currentPosition])
        inc cycleLength
      let commonDivisor = computeGcd(overallLcm, cycleLength)
      let growthFactor = cycleLength div commonDivisor
      if growthFactor > maxShuffles div overallLcm:
        exceedsRange = true
        break
      overallLcm = overallLcm * growthFactor
```

`visitedPosition` ensures each index enters the inner loop at most once across the entire run. Dividing `maxShuffles` before multiplying stops overflow even when many prime cycle lengths appear.

Range count and buffered output: turns the final LCM into the row count and writes via one buffer.

```nim
  let matchingRows: int64 =
    if exceedsRange:
      if minShuffles == 0'i64: 1'i64 else: 0'i64
    elif minShuffles == 0'i64:
      maxShuffles div overallLcm + 1'i64
    else:
      maxShuffles div overallLcm - (minShuffles - 1'i64) div overallLcm

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($matchingRows)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Checking `exceedsRange` and `minShuffles == 0` separately keeps row 1 counted without subtracting a negative number. Flushing through `outputBuffer` keeps output writing uniform and clean.

## Complexity

Cost line: one bulk scan, one linear walk over permutation cycles, and at most `N` GCD calls bounded by `log(min(overallLcm, cycleLength))`.

This table summarizes time and space across all phases.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(N)` | `O(input bytes + N)` |
| Cycle walk | `O(N)` | `O(N)` |
| LCM folding | `O(N)` total | `O(1)` |
| Count and output | `O(1)` | `O(1)` |
| Total | `O(N)` | `O(N)` |

Each GCD takes `O(log cycleLength)` steps, and all cycle lengths sum to at most `N`. Total GCD work stays `O(N)` because `log(x) <= x` for every positive integer. A naive row-by-row simulation takes `O(N * B)`, which explodes when `B` reaches `10^12`.

One pass over the permutation cycles solves `N = 500 000` and `B = 10^12` cleanly inside linear memory.
