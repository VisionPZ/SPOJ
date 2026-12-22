# SCPC11G - Indomie (SPOJ)

<https://www.spoj.com/problems/SCPC11G/>

## Problem

Each of `N` people in front of Amjad picks one item from Rice, Sugar, or Indomie. Rice and Sugar never run out, and at most `S` packets of Indomie remain.

Every valid queue choice is equally likely. Compute the percentage probability that at least one Indomie remains for Amjad.

Input contains one pair of integers `N` and `S` per test case until end of file. Output one percentage per line with five digits after the decimal point.

The table below lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| People in front `N` | `1 <= N <= 50` |
| Indomie left `S` | `0 <= S <= 50` |
| Time limit | `0.903 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

All bounds are tiny, so only `2550` distinct pairs exist.

Sample input:

```
2 1
3 2
4 0
4 1
10 10
14 9
30 14
```

Sample output:

```
50.00000
76.92308
0.00000
33.33333
99.99831
98.65515
95.16071
```

## Idea

Sort queue outcomes like balls dropped into numbered bins, one bin per Indomie count `k`. The table below shows each answer takes `O(1)` lookup time after one tiny startup pass.

A valid sequence uses at most `S` Indomies, and Amjad gets one when strictly fewer than `S` are taken. Listing all `3^50` sequences fails instantly because the count exceeds `7 * 10^23`.

One Pascal-style dynamic table counts every bin in 128-bit unsigned integers and stores every formatted percentage string once. Every query then prints one prebuilt string from a fixed 2D array.

## Why It Works

1. If `k` people pick Indomie, the other `N - k` people each choose Rice or Sugar in `2` ways. That bin holds `C(N, k) * 2^(N - k)` sequences.
2. Each added person either picks Indomie (moving from bin `k - 1`) or picks Rice or Sugar (doubling bin `k`). That gives `count[N][k] = count[N - 1][k - 1] + 2 * count[N - 1][k]`.
3. Valid outcomes are the bins from `0` through `min(N, S)`. Their total is `prefix[N][min(N, S)]`.
4. Favorable outcomes leave at least one packet for Amjad, so at most `S - 1` packets are taken. For `S = 0`, the probability is `0.00000`.
5. For `S > N`, every person can take Indomie and packets still remain. The probability is `100.00000`.
6. The largest bin sum is `3^50`, which fits in `80` bits. Multiplying by `10^7` fits in `103` bits, safely inside two `64`-bit words (`BigUint`).
7. Exact binary long division computes `floor(10^7 * numerator / denominator)` with no floating-point drift. Checking `2 * remainder >= denominator` rounds half up to five decimal places.

The table below lists each formula used by the program.

| Term | Formula |
|---|---|
| Transition | `count[N][k] = count[N - 1][k - 1] + 2 * count[N - 1][k]` |
| Base row | `count[0][0] = 1` |
| Prefix sum | `prefix[N][s] = sum_{k=0..s} count[N][k]` |
| Scaled ratio | `round(10000000 * prefix[N][S - 1] / prefix[N][S])` |

Every integer stays non-negative and exact inside 128 bits.

For sample case `3 2`, bin counts are computed row by row as shown below.

| `k` | `C(3, k)` | `2^(3 - k)` | Bin count | Prefix sum |
|---|---|---|---|---|
| `0` | `1` | `8` | `8` | `8` |
| `1` | `3` | `4` | `12` | `20` |
| `2` | `3` | `2` | `6` | `26` |

Favorable outcomes equal `20` and valid outcomes equal `26`, giving `20 / 26 = 76.92308%`.

## Code

Role: represent unsigned 128-bit integers for exact counts and scaled products.

```nim
type BigUint = object
  highWord: uint64
  lowWord: uint64
```

Two `64`-bit words hold up to `2^128 - 1`. That covers `10^7 * 3^50` with `25` bits to spare.

Role: divide `numerator * 10^7` by `denominator` and round half up with no floats.

```nim
proc roundRatioScaled(numerator: BigUint, denominator: BigUint): uint64 =
  var remainder = multiplySmall(numerator, scaleFactor)
  var quotient: uint64 = 0'u64
  for bitIndex in countdown(topQuotientBit, 0):
    let shiftedDenominator = shiftLeftBig(denominator, bitIndex)
    if atLeastBig(remainder, shiftedDenominator):
      remainder = subBig(remainder, shiftedDenominator)
      quotient = quotient or (1'u64 shl bitIndex)
  if atLeastBig(addBig(remainder, remainder), denominator):
    quotient += 1'u64
  result = quotient
```

The quotient lies in `0 .. 10^7`, so `24` bits (`bitIndex` from `23` to `0`) cover every possible value. Doubling the remainder avoids fractions when rounding half up, and the loop costs `24` shifts and comparisons.

Role: fill the DP counts, cumulative prefix sums, and formatted output strings once at startup.

```nim
proc buildAnswerTable(): array[maxPeople + 1, array[maxStock + 1, string]] =
  var countTable: array[maxPeople + 1, array[maxStock + 1, BigUint]]
  countTable[0][0] = BigUint(highWord: 0'u64, lowWord: 1'u64)
  for peopleCount in 1 .. maxPeople:
    let prevFirst = countTable[peopleCount - 1][0]
    countTable[peopleCount][0] = addBig(prevFirst, prevFirst)
    for takenCount in 1 .. peopleCount:
      let pickIndomie = countTable[peopleCount - 1][takenCount - 1]
      let pickOther = countTable[peopleCount - 1][takenCount]
      countTable[peopleCount][takenCount] = addBig(pickIndomie, addBig(pickOther, pickOther))

  for peopleCount in 1 .. maxPeople:
    var prefixSum: array[maxStock + 1, BigUint]
    prefixSum[0] = countTable[peopleCount][0]
    for takenCount in 1 .. peopleCount:
      prefixSum[takenCount] = addBig(prefixSum[takenCount - 1], countTable[peopleCount][takenCount])
    result[peopleCount][0] = zeroPercent
    for stockCount in 1 .. peopleCount:
      let scaled = roundRatioScaled(prefixSum[stockCount - 1], prefixSum[stockCount])
      result[peopleCount][stockCount] = formatPercent(scaled)
```

The outer loops run `50` steps and each inner loop visits at most `50` entries. Setting `countTable[peopleCount][0]` separately avoids reading index `-1`, and building all strings once removes formatting from the query loop.

Role: read integers from the buffered input with a hand digit scanner.

```nim
proc nextInt(inputData: string, scanPos: var int, hasValue: var bool): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit >= 0 and digit <= 9:
      break
    scanPos += 1
  if scanPos >= totalLen:
    hasValue = false
    return 0
  hasValue = true
  var value = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    scanPos += 1
  result = value
```

The scanner skips blank lines, tabs, spaces, and carriage returns while allocating nothing. `hasValue` stops the main loop cleanly at end of file, and leading zeros fold naturally into `value`.

Role: buffer bulk output and answer each pair with one array lookup.

```nim
    if stockCount <= 0:
      outputBuffer.add(zeroPercent)
    elif stockCount > peopleCount:
      outputBuffer.add(fullPercent)
    else:
      outputBuffer.add(answerTable[peopleCount][stockCount])
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

Checking `stockCount <= 0` and `stockCount > peopleCount` prevents out-of-bounds reads on `answerTable`. Flushing every `262144` bytes keeps memory flat and avoids per-line write overhead.

## Complexity

The table below lists time and space by phase. Here `M = 50` bounds `N` and `S`, and `Q` counts test cases.

| Phase | Time | Space |
|---|---|---|
| Startup table and prefix sums | `O(M^2)` | `O(M^2)` |
| Input scan and output writes | `O(input bytes + Q)` | `O(input bytes + B)` |
| Total | `O(M^2 + input bytes + Q)` | `O(M^2 + input bytes + B)` |

Here `B = 262144` is the output flush block size in bytes.

Naive sequence enumeration takes `O(3^N)` per test case, whereas precomputing the small table answers every query in `O(1)` time.
