# CAPPIZZA — Caper Pizza (SPOJ)

https://www.spoj.com/problems/CAPPIZZA/

## Problem

A circular pizza sits centered at the origin with capers and peppercorns at given `(x, y)` coordinates. Determine whether a single straight cut divides the pizza into two equal-area halves with equal caper counts and equal peppercorn counts.

Each test case starts with two even integers `c` and `p` separated by a space. The next `c` lines hold `(x, y)` coordinates for capers, and the next `p` lines hold coordinates for peppercorns.

A blank line follows each test case, and `-1 -1` ends the input with no output. Print `YES` when a valid cut exists, or `NO` otherwise, one answer per line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Total toppings `c + p` | Even integer, `2 <= c + p <= 30000` |
| Counts `c` and `p` | Even integers, `c >= 0`, `p >= 0` |
| Minimum angle gap | At least `10^-6` degrees modulo `180` degrees |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All points lie strictly away from every valid cut line and never share a line through the origin.

Sample input:

```text
2 2
1 1
1 0
0 1
-1 1

2 2
1 1
-1 1
0 1
0.1 -1

-1 -1
```

Sample output:

```text
NO
YES
```

## Idea

Imagine spinning a ruler across the center of a clock face from `0` to `180` degrees. Fold every topping into the upper half-plane (positive `y`, or positive `x` when `y = 0`). Sort those rays by slope key `-x / y` with radix sort.

Sweep the ruler across the sorted rays in `O(n)` time per case. Track `capersIn` and `peppersIn` inside the active half-plane, and print `YES` when both hit `c / 2` and `p / 2`. Checking every gap directly takes `O(n^2)` time.

## Why It Works

1. Any straight cut splitting a circle into equal areas passes through the center `(0, 0)`.
2. A line at angle `theta` and the line at `theta + 180` degrees form the same cut with the two halves swapped. Sweeping `theta` from `0` to `180` degrees checks every distinct cut.
3. Flipping a lower-half point `(x, y)` to `(-x, -y)` places its line into the upper half-plane without changing which cut hits it.
4. For upper-half points with `y > 0`, the value `-x / y` equals `-cot(theta)` and rises strictly from negative infinity to positive infinity. Points on the positive `x`-axis (`y = 0`) get the smallest key `0'u64` and come first.
5. When the rotating cut crosses an upper-half ray, that topping leaves the active half-plane, so its count drops by `1`. When it crosses a flipped lower-half ray, the original topping enters the active half-plane, so its count rises by `1`.
6. No two points lie within `10^-6` degrees modulo `180` degrees, so every slope key order stays well separated. Storing each number as `(mantissaValue, exp10)` avoids overflow or underflow during division.

This table maps each formula term to its role in the sweep.

| Term | Role |
| --- | --- |
| `inUpper` | True when `y > 0`, or when `y = 0` and `x > 0` |
| `slope = -xVal / yVal` | Strictly increasing ray order across `(0, 180)` degrees |
| `sortKey` | Order-preserving `uint64` image of `slope` for radix sorting |
| `tag` | Encodes topping type and half-plane crossing direction (`+1` or `-1`) |
| `neededCapers` | Target caper count `capersCount div 2` |
| `neededPeppers` | Target peppercorn count `peppersCount div 2` |

Each folded point carries one crossing event, turning the geometric search into a prefix update.

This table walks through the second sample case (`2 2`: capers `(1, 1)`, `(-1, 1)`, peppers `(0, 1)`, `(0.1, -1)`). Initially `capersIn = 2` and `peppersIn = 1`, with target `(1, 1)`.

| Step | Point | Type | Original half | Key `-x / y` | Delta `(C, P)` | Active `(C, P)` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `(1, 1)` | Caper | upper | `-1.0` | `(-1, 0)` | `(1, 1)` match |
| 2 | `(0, 1)` | Pepper | upper | `0.0` | `(0, -1)` | `(1, 0)` |
| 3 | `(0.1, -1)` | Pepper | lower | `0.1` | `(0, +1)` | `(1, 1)` match |
| 4 | `(-1, 1)` | Caper | upper | `1.0` | `(-1, 0)` | `(0, 1)` |

Step `1` hits `(1, 1)`, so the program outputs `YES`.

## Code

Each block appears verbatim from `solution.nim`.

Role: parse a floating-point coordinate as `(mantissaValue, exp10)`.

```nim
proc nextScaledFloat(inputData: string, scanPos: var int, inputLen: int): ScaledFloat =
  skipWhitespace(inputData, scanPos, inputLen)
  var isNegative = false
  if scanPos < inputLen:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var mantissa = 0'i64
  var sigDigits = 0
  var extraExp = 0
  while scanPos < inputLen:
    let digit = int(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    if sigDigits == 0 and digit == 0:
      inc scanPos
      continue
    if sigDigits < maxSigDigits:
      mantissa = mantissa * 10'i64 + int64(digit)
      inc sigDigits
    else:
      inc extraExp
    inc scanPos
  if scanPos < inputLen and inputData[scanPos] == '.':
    inc scanPos
    while scanPos < inputLen:
      let digit = int(inputData[scanPos]) - firstDigitCode
      if digit < 0 or digit > 9:
        break
      if sigDigits == 0 and digit == 0:
        dec extraExp
      elif sigDigits < maxSigDigits:
        mantissa = mantissa * 10'i64 + int64(digit)
        inc sigDigits
        dec extraExp
      inc scanPos
  if scanPos < inputLen and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var expNegative = false
    if scanPos < inputLen:
      if inputData[scanPos] == '-':
        expNegative = true
        inc scanPos
      elif inputData[scanPos] == '+':
        inc scanPos
    var expValue = 0
    while scanPos < inputLen:
      let digit = int(inputData[scanPos]) - firstDigitCode
      if digit < 0 or digit > 9:
        break
      if expValue < maxExponentLimit:
        expValue = expValue * 10 + digit
      inc scanPos
    if expNegative:
      extraExp = extraExp - expValue
    else:
      extraExp = extraExp + expValue
  if mantissa == 0'i64:
    return ScaledFloat(mantissaValue: 0.0, exp10: 0)
  var value = float64(mantissa) / pow10Small[sigDigits - 1]
  if isNegative:
    value = -value
  result = ScaledFloat(mantissaValue: value, exp10: extraExp + (sigDigits - 1))
```

The loop runs once per input byte with cost `O(L)` for token length `L`. Keeping `exp10` separate prevents overflow on coordinates like `1e350`.

Role: fold a point into the upper half-plane and build its sortable `RayEntry`.

```nim
proc makeEntry(xCoord: ScaledFloat, yCoord: ScaledFloat, isCaper: bool, inUpper: var bool): RayEntry {.inline.} =
  let xZero = xCoord.mantissaValue == 0.0
  let yZero = yCoord.mantissaValue == 0.0
  var xVal = xCoord.mantissaValue
  var yVal = yCoord.mantissaValue
  inUpper = (yVal > 0.0) or (yZero and xVal > 0.0)
  if not inUpper:
    xVal = -xVal
    yVal = -yVal
  var key: uint64
  if yZero:
    key = minSortKey
  elif xZero:
    key = floatToSortKey(0.0)
  else:
    let slope = scaleByPow10(-xVal / yVal, xCoord.exp10 - yCoord.exp10)
    key = floatToSortKey(slope)
  var entryTag: uint8
  if isCaper:
    if inUpper:
      entryTag = upperCaperTag
    else:
      entryTag = lowerCaperTag
  else:
    if inUpper:
      entryTag = upperPepperTag
    else:
      entryTag = lowerPepperTag
  result = RayEntry(sortKey: key, tag: entryTag)
```

Checking `yZero` first sends positive `x`-axis rays to `minSortKey` and avoids division by zero. The block runs in `O(1)` time per point.

Role: convert an IEEE 754 `float64` into an order-preserving `uint64`.

```nim
proc floatToSortKey(value: float64): uint64 {.inline.} =
  var cleanValue = value
  if cleanValue == 0.0:
    cleanValue = 0.0
  let bits = cast[uint64](cleanValue)
  if (bits and signBitMask) != 0'u64:
    result = not bits
  else:
    result = bits xor signBitMask
```

Normalizing `-0.0` to `+0.0` keeps all zeros at one key. This transform runs in `O(1)` time and enables linear-time radix sorting.

Role: sort `RayEntry` items by `sortKey` without comparison recursion.

```nim
proc sortEntries(entries: var seq[RayEntry], scratch: var seq[RayEntry], count: int): bool =
  if count <= insertionThreshold:
    insertionSortEntries(entries, count)
    return false
  var counts: array[radixBuckets, int]
  var inScratch = false
  var shift = 0
  while shift < 64:
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
    if not inScratch:
      for idx in 0 ..< count:
        inc counts[int((entries[idx].sortKey shr shift) and radixMask)]
      let firstBucket = int((entries[0].sortKey shr shift) and radixMask)
      if counts[firstBucket] != count:
        var runningSum = 0
        for bucket in 0 ..< radixBuckets:
          let bucketCount = counts[bucket]
          counts[bucket] = runningSum
          runningSum = runningSum + bucketCount
        for idx in 0 ..< count:
          let item = entries[idx]
          let bucket = int((item.sortKey shr shift) and radixMask)
          let destPos = counts[bucket]
          scratch[destPos] = item
          counts[bucket] = destPos + 1
        inScratch = true
    else:
      for idx in 0 ..< count:
        inc counts[int((scratch[idx].sortKey shr shift) and radixMask)]
      let firstBucket = int((scratch[0].sortKey shr shift) and radixMask)
      if counts[firstBucket] != count:
        var runningSum = 0
        for bucket in 0 ..< radixBuckets:
          let bucketCount = counts[bucket]
          counts[bucket] = runningSum
          runningSum = runningSum + bucketCount
        for idx in 0 ..< count:
          let item = scratch[idx]
          let bucket = int((item.sortKey shr shift) and radixMask)
          let destPos = counts[bucket]
          entries[destPos] = item
          counts[bucket] = destPos + 1
        inScratch = false
    shift = shift + radixBits
  result = inScratch
```

Small inputs up to `48` points use insertion sort to avoid bucket setup overhead. Larger inputs run up to `8` byte passes and skip uniform bytes, costing `O(n)` time.

Role: sweep the sorted rays and test both target counts after each crossing.

```nim
proc canSplitPizza(entries: seq[RayEntry], count: int, neededCapers: int, neededPeppers: int, startCapers: int, startPeppers: int): bool =
  var capersIn = startCapers
  var peppersIn = startPeppers
  if capersIn == neededCapers and peppersIn == neededPeppers:
    return true
  for idx in 0 ..< count:
    let entryTag = entries[idx].tag
    if entryTag == upperCaperTag:
      dec capersIn
    elif entryTag == lowerCaperTag:
      inc capersIn
    elif entryTag == upperPepperTag:
      dec peppersIn
    else:
      inc peppersIn
    if capersIn == neededCapers and peppersIn == neededPeppers:
      return true
  result = false
```

Checking the initial state before the loop catches cases where the `x`-axis cut already splits both toppings evenly. The sweep runs once over `count` items in `O(n)` time.

## Complexity

Let `n = c + p` be the number of toppings in one test case, and `B` the total input byte length.

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and coordinate scan | `O(B)` | `O(B)` |
| Upper-half fold and key build | `O(n)` | `O(n)` |
| `8`-pass byte radix sort | `O(n)` | `O(n)` |
| Half-plane sweep | `O(n)` | `O(1)` |
| Buffered output | `O(1)` per case | `O(1)` fixed block |
| Total per test case | `O(n)` | `O(n)` |

The radix sort uses `256` buckets and avoids `O(n log n)` comparison chains, while the naive all-pairs angle check takes `O(n^2)` time. Overall cost stays linear in both input bytes and topping count.
