# COMPLETE — Complete the Set (SPOJ)

https://www.spoj.com/problems/COMPLETE/

## Problem

Given distinct 16-bit integers, find the fewest extras needed so that every subset AND and OR stays inside the set. Return zero when the input set is already closed under both operations.

The first integer gives the number of test cases (under 1100). Each test case starts with an integer count `n` (`n > 1`), followed by `n` distinct integers `a_i` (`0 <= a_i < 2^16`). Output one line per case formatted as `Case #k: ans`, where `k` starts at 1.

The table lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases | `< 1100` |
| Set size `n` | `n > 1`, distinct |
| Element range | `0 <= a_i < 2^16` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every input value fits in 16 bits, so at most 16 bit positions vary.

Sample input:

```text
4
5
0 1 3 5 7
2
2 4
3
3 7 11
3
1 2 4
```

Sample output:

```text
Case #1: 0
Case #2: 2
Case #3: 1
Case #4: 5
```

## Idea

Think of each bit position as a switch wired to one-way rules discovered from the input rows. Any rule saying "when switch `b` is on, switch `c` must be on" survives every bitwise AND and OR. The smallest closed set holds every bit pattern that obeys all surviving rules, plus the fixed always-zero and always-one bits.

In one pass over the input, compute `commonOnes`, `unionBits`, and `andWhenBitSet[b]` for each bit `b`. Group varying bits with the same implied mask into equivalence classes and drop isolated classes, which each double the count.

Count valid assignments to the remaining classes with meet-in-the-middle bitmasks. A naive closure loop inserts up to 65536 elements and checks pairs repeatedly, which costs far more work per case.

The answer is the number of rule-respecting bit patterns minus `n`.

## Why It Works

1. Bitwise AND and OR preserve every implication `bit b -> bit c` that holds across all input values.
2. Bits always equal to 0 stay 0, and bits always equal to 1 stay 1, in every generated value.
3. Conversely, take any pattern obeying all fixed bits and implications. For each 1-bit `b` and 0-bit `c`, some input value has `b = 1` and `c = 0`.
4. ANDing those chosen input values for one fixed `b` produces a member with `b = 1` and every 0-bit cleared. ORing those members over all 1-bits produces the exact target pattern.
5. Two varying bits share the same equivalence class when they have identical implied masks inside `varyingMask`, so they always match in every valid pattern.
6. An isolated class has no rules linking it to any other class, so it multiplies the valid count by 2 independently.
7. Split the remaining `activeCount <= 16` classes into two halves of size at most 8. Each half holds at most 256 subsets, stored in four 64-bit words.

The table maps each program term to its mathematical role.

| Term | Role |
| :--- | :--- |
| `commonOnes` | Bits equal to 1 in every input value |
| `unionBits` | Bits equal to 1 in at least one input value |
| `varyingMask` | `unionBits xor commonOnes`, bits that can take 0 or 1 |
| `andWhenBitSet[b]` | AND of all input values where bit `b` is 1 |
| `upMask[c]` | Classes forced to 1 when class `c` is 1 |
| `downMask[c]` | Classes forced to 0 when class `c` is 0 |
| `isolatedCount` | Varying classes with no rule to any other class |
| `activeCount` | Remaining coupled classes, split into two halves of at most 8 |

Subtracting `elementCount` from `activeTotal shl isolatedCount` yields the exact missing count.

Worked example on `{3, 6, 7, 11}` (`0011`, `0110`, `0111`, `1011`):

- `commonOnes = 2` (bit 1 is always 1) and `unionBits = 15`.
- `varyingMask = 15 xor 2 = 13`, leaving bits `0`, `2`, and `3`.
- Implied masks inside `varyingMask`: bit `0 -> {0}` (`1`), bit `2 -> {2}` (`4`), bit `3 -> {0, 3}` (`9`).
- Bit `2` is isolated, so `isolatedCount = 1`.
- Coupled bits `0` and `3` obey `bit 3 -> bit 0`, allowing 3 assignments: `(0, 0)`, `(1, 0)`, and `(1, 1)`.
- Complete set size is `3 * 2 = 6` (`{2, 3, 6, 7, 11, 15}`), so the missing count is `6 - 4 = 2`.

## Code

Input reader and integer scanner — parses non-negative integers from one buffered string without per-token allocation.

```nim
proc readNextInt(inputText: string, scanPos: var int): int =
  let textLen = inputText.len
  while scanPos < textLen and (inputText[scanPos] < '0' or inputText[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < textLen and inputText[scanPos] >= '0' and inputText[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputText[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue
```

`scanPos` advances once across the whole input buffer in linear time.
Skipping non-digits handles spaces, tabs, blank lines, and CRLF line endings.
Subtracting `firstDigitValue` (`48`) converts ASCII digits without library calls.

Bit-count helper — counts set bits in one 64-bit word using fixed bitwise steps.

```nim
proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  int((bits * 0x0101010101010101'u64) shr 56)
```

Each leaf evaluates four words in constant time with no lookup table or compiler built-in.
Unsigned arithmetic wraps cleanly across compiler settings.

Right-half search — enumerates valid assignments to `rightCount` classes while intersecting allowed left-half masks.

```nim
proc countRightAssignments(
  rightIdx: int,
  forcedZeroMask: int,
  forcedOneMask: int,
  maskWord0: uint64,
  maskWord1: uint64,
  maskWord2: uint64,
  maskWord3: uint64
): int =
  if (maskWord0 or maskWord1 or maskWord2 or maskWord3) == 0'u64:
    return 0
  if rightIdx == rightCount:
    return popcount64(maskWord0) + popcount64(maskWord1) + popcount64(maskWord2) + popcount64(maskWord3)
  var subtotal = 0
  let selfBit = 1 shl rightIdx
  if (forcedOneMask and selfBit) == 0:
    subtotal = subtotal + countRightAssignments(
      rightIdx + 1,
      forcedZeroMask or rightDown[rightIdx],
      forcedOneMask,
      maskWord0 and allowWhenZero[rightIdx][0],
      maskWord1 and allowWhenZero[rightIdx][1],
      maskWord2 and allowWhenZero[rightIdx][2],
      maskWord3 and allowWhenZero[rightIdx][3]
    )
  if (forcedZeroMask and selfBit) == 0:
    subtotal = subtotal + countRightAssignments(
      rightIdx + 1,
      forcedZeroMask,
      forcedOneMask or rightUp[rightIdx],
      maskWord0 and allowWhenOne[rightIdx][0],
      maskWord1 and allowWhenOne[rightIdx][1],
      maskWord2 and allowWhenOne[rightIdx][2],
      maskWord3 and allowWhenOne[rightIdx][3]
    )
  subtotal
```

Passing four `uint64` words avoids copying arrays during recursion.
The early zero check prunes dead branches immediately.
Because `rightCount <= 8`, at most 256 leaves are reached per test case.

Case solver — builds the compressed poset, strips isolated classes, and computes `activeTotal shl isolatedCount`.

```nim
  let leftCount = activeCount div 2
  rightCount = activeCount - leftCount
  let leftFullMask = (1 shl leftCount) - 1
  let leftStateCount = 1 shl leftCount

  var validLeft: array[4, uint64]
  for leftState in 0..<leftStateCount:
    var isValid = true
    for leftIdx in 0..<leftCount:
      if (leftState and (1 shl leftIdx)) != 0:
        let requiredBits = activeUp[leftIdx] and leftFullMask
        if (leftState and requiredBits) != requiredBits:
          isValid = false
          break
    if isValid:
      let wordIdx = leftState shr 6
      validLeft[wordIdx] = validLeft[wordIdx] or (1'u64 shl (leftState and 63))
```

Both `leftCount` and `rightCount` are at most 8, so every left subset fits in 256 bits (`4` words).
`validLeft` marks each subset of the left half that satisfies all rules inside the left half.
The right-half recursion then counts all compatible left subsets at each valid right assignment.

Main driver — reads stdin in full, aggregates bit rules per case, and flushes output in 256 KiB blocks.

```nim
  for caseIndex in 1..caseCount:
    let elementCount = readNextInt(inputData, scanPos)
    for bitIndex in 0..<bitWidth:
      andWhenBitSet[bitIndex] = fullMask
    var commonOnes = fullMask
    var unionBits = 0
    for itemIndex in 0..<elementCount:
      let elementValue = readNextInt(inputData, scanPos)
      commonOnes = commonOnes and elementValue
      unionBits = unionBits or elementValue
      var bitValue = 1
      for bitIndex in 0..<bitWidth:
        if (elementValue and bitValue) != 0:
          andWhenBitSet[bitIndex] = andWhenBitSet[bitIndex] and elementValue
        bitValue = bitValue shl 1
    let varyingMask = unionBits xor commonOnes
    let completeSize = countUpperSets(varyingMask, andWhenBitSet)
    let missingCount = completeSize - elementCount
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    outputBuffer.add $missingCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
```

Each element updates all 16 implied bit masks in a single tight pass.
`commonOnes` and `unionBits` isolate `varyingMask` without sorting or hashing the input set.
Output accumulates in `outputBuffer` and flushes once the buffer reaches `flushBlockBytes` (`262144` bytes).

## Complexity

Let `w = 16` be the bit width and `k <= w` be the number of varying bit classes.

The table breaks down time and space by phase for one test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and bit masks | `O(n * w)` | `O(input)` total |
| Class compression and poset | `O(w^2)` | `O(w)` |
| Left-half table build | `O(2^(k/2) * k)` | `O(w)` words |
| Right-half masked search | `O(2^(k/2))` | `O(k)` stack |
| Total per case | `O(n * w + w * 2^(w/2))` | `O(w)` working |

With `w = 16`, `2^(w/2) = 256`, so each case takes at most a few thousand bit operations beyond reading the input.

A naive closure queue explores up to `2^w = 65536` elements and tests pairs repeatedly, costing far more work per case.
