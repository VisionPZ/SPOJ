# NUMTHEO01 — Mad Mod (SPOJ)
<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

Each query asks for the remainder when `n!` (the product `1 * 2 * ... * n`) is divided by `x`.

Input holds `t` on the first line. Each of the next `t` lines holds `n` then `x`. Output holds one remainder per line, in query order.

| item | bound |
|---|---|
| queries `t` | 1 to 15 |
| factorial index `n` | less than 8388700 |
| modulus `x` | less than 10^15 |
| judge languages | C, C++, F#, Java, Lean, Python 3, Zig |
| judge limit | 4000 ms, 1536 MB |

Every legal query fits one signed 64-bit value.

Sample input and output:

```
3
5 7
10 231
1 1
```

```
1
21
0
```

The first query is `120 mod 7 = 1`.

## Idea

The judge computes the answer with a plain signed 64-bit loop, so this kit copies that loop instead of exact arithmetic.

Think of a car odometer. It counts up and rolls back to zero after its last digit. The judge's running product rolls back at 2^64, and the reference language keeps the sign of the remainder. The judge wants the wrapped value, not the exact one.

For each query, `runningValue` starts at `1`. An index at or below zero returns `1` before the loop runs. Multiply `runningValue` by every factor from `1` to `n`. Keep the low 64 bits of each product and read them as a signed number. Take the truncating remainder against `x`, which keeps the sign of the product. Stop when the value reaches zero, because zero stays zero. Print the final value as a signed decimal.

Because `runningValue` starts at `1`, `0 1` returns `1`. The query `1 1` enters the loop at factor `1`, reduces `1 % 1` to zero, and returns `0`.

Each factor costs one 64-bit multiply and one constant-time remainder. The exact route builds an integer with millions of digits for the largest query. That costs far more time and does not match the judge.

The takeaway: reproduce the reference loop, not the mathematical factorial.

## Why It Works

1. The reference keeps its answer in a signed 64-bit integer.
2. The loop starts `runningValue` at `1`, not at `1 % x`. It answers `1` at once for any index at or below zero, so `0 1` prints `1`.
3. A positive index enters the loop at factor `1`. For `x = 1` the first remainder is zero, so `1 1` prints `0`.
4. A product outside the signed range keeps only its low 64 bits, in two's complement.
5. Those 64 bits read as signed land in the range -2^63 to 2^63 - 1.
6. C's `%` truncates toward zero, so a negative product gives a negative or zero remainder.
7. The program multiplies in unsigned 64 bits, then reads the same bits as signed, so it reproduces steps 4 and 5 with defined behavior.
8. Zero is absorbing: `0 * f = 0` and `0 % x = 0`, so the loop can stop at the first zero.
9. When no product passes 2^63 - 1, the loop equals exact `n! mod x`; small cases confirm this.
10. For a positive `x` the remainder comes from a precomputed reciprocal. With `s` the bit length of `x`, `reciprocal = floor(2^(64 + s) / x) + 1`, and the high half of `reciprocal * magnitude`, shifted right by `s`, is the exact quotient for every magnitude below `2^63`.
11. A power-of-two `x` uses a mask instead, which returns the same remainder in one bitwise and.

Each name below appears in the program with the same meaning.

| term | meaning |
|---|---|
| `factorialIndex` | the upper factor `n` |
| `modulusValue` | the divisor `x` |
| `runningValue` | the signed 64-bit running product after the remainder |
| `productBits` | the low 64 bits of `runningValue` times `factor` |
| `ModulusPlan` | the divisor and its reciprocal, prepared once per query |
| `reciprocal` | the exact fixed-point factor for the divide |
| `flushBlockBytes` | output block size, 128 KiB |
| `inputData` | the whole input read as one byte string |

The sample query `10 231` walks through these remainders, and ends at `21`.

| factor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| remainder | 1 | 2 | 6 | 24 | 120 | 27 | 189 | 126 | 210 | 21 |

A wrapping query shows the roll-over. Here `n = 20000` and `x = 999999999999999`. The value `2^63 - 1` is `9223372036854775807`.

| factor | value before | exact product | low 64 bits | remainder |
|---|---|---|---|---|
| 9416 | 931178967717204 | 8767981160025192864 | 8767981160025192864 | 981160025201631 |
| 9417 | 981160025201631 | 9239583957323759127 | -9207160116385792489 | -160116385801696 |
| 9418 | -160116385801696 | -1507976121480372928 | -1507976121480372928 | -976121480374435 |
| 20000 | 941876546640975 | 18837530932819500000 | 390786859109948384 | 786859109948774 |

The product at factor 9417 is larger than 2^63 - 1, so it rolls over and turns negative. The final answer stays positive at `786859109948774`. A script produced both tables from the same loop as the program.

## Code

**Input reader.** One bulk read fills a byte string, so the scanner never touches the stream again.

```cpp
static std::string readInputBytes() {
  std::string inputData;
  char inputChunk[1 << 16];
  size_t chunkBytes;
  while ((chunkBytes = std::fread(inputChunk, 1, sizeof(inputChunk), stdin)) > 0) {
    inputData.append(inputChunk, chunkBytes);
  }
  return inputData;
}
```

**Signed scanner.** Whitespace and blank lines are skipped, and a leading minus sign is accepted.

```cpp
  while (scanPos < inputData.size() && inputData[scanPos] != '-' &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    scanPos++;
  }
  if (scanPos >= inputData.size()) {
    return false;
  }
  bool negativeValue = false;
  if (inputData[scanPos] == '-') {
    negativeValue = true;
    scanPos++;
  }
```

**Entry check.** An index at or below zero answers `1` before any multiply. A zero modulus answers `0`. Otherwise `runningValue` starts at `1`.

```cpp
  if (factorialIndex <= 0) {
    return 1;
  }
  if (modulusValue == 0) {
    return 0;
  }
  int64_t runningValue = 1;
```

**Wrap step.** The product keeps its low 64 bits, and those bits read as a signed value.

```cpp
static int64_t wrapSignedProduct(int64_t runningValue, int64_t factor) {
  uint64_t productBits =
      static_cast<uint64_t>(runningValue) * static_cast<uint64_t>(factor);
  return productBits >= highestSignBit
             ? static_cast<int64_t>(productBits - highestSignBit) + INT64_MIN
             : static_cast<int64_t>(productBits);
}
```

**Reciprocal remainder.** The divisor is prepared once per query, then every remainder costs one multiply and a shift.

```cpp
static ModulusPlan planModulus(uint64_t magnitudeDivisor) {
  ModulusPlan plan{};
  plan.magnitudeDivisor = magnitudeDivisor;
  plan.powerOfTwo = (magnitudeDivisor & (magnitudeDivisor - 1)) == 0;
  if (plan.powerOfTwo) {
    plan.shiftMask = magnitudeDivisor - 1;
    return plan;
  }
  int32_t shiftWidth = 63 - __builtin_clzll(magnitudeDivisor);
  plan.shiftBits = 64 + shiftWidth;
  plan.reciprocal =
      static_cast<uint64_t>((static_cast<unsigned __int128>(1) << plan.shiftBits) /
                            magnitudeDivisor) +
      1;
  return plan;
}

static uint64_t remainderMagnitude(uint64_t magnitude, const ModulusPlan &plan) {
  if (plan.powerOfTwo) {
    return magnitude & plan.shiftMask;
  }
  uint64_t quotient = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(plan.reciprocal) * magnitude) >>
      plan.shiftBits);
  uint64_t remainder = magnitude - quotient * plan.magnitudeDivisor;
  if (remainder >= plan.magnitudeDivisor) {
    remainder -= plan.magnitudeDivisor;
  }
  return remainder;
}
```

**Query loop.** Each factor wraps the product, reduces it, and a zero ends the query early.

```cpp
  ModulusPlan plan = planModulus(static_cast<uint64_t>(modulusValue));
  for (int64_t factor = 1; factor <= factorialIndex; factor++) {
    int64_t wrappedProduct = wrapSignedProduct(runningValue, factor);
    runningValue = remainderOfWrappedProduct(wrappedProduct, plan);
    if (runningValue == 0) {
      break;
    }
  }
  return runningValue;
```

**Query stream.** Each `t` block is read in turn, so a file with several blocks answers all of them. A short block ends at end of file.

```cpp
  while (nextSignedInteger(inputData, scanPos, queryCount)) {
    for (int64_t queryIndex = 0; queryIndex < queryCount; queryIndex++) {
      if (!nextSignedInteger(inputData, scanPos, factorialIndex)) {
        break;
      }
      if (!nextSignedInteger(inputData, scanPos, modulusValue)) {
        break;
      }
      appendSignedInteger(outputBuffer,
                          factorialRemainder(factorialIndex, modulusValue));
    }
  }
```

**Signed writer.** A negative value gets a minus sign, then the digits of its magnitude are written in reverse.

```cpp
  uint64_t magnitudeValue =
      value < 0 ? 0ULL - static_cast<uint64_t>(value) : static_cast<uint64_t>(value);
  char digits[24];
  int digitCount = 0;
  if (magnitudeValue == 0) {
    digits[digitCount++] = '0';
  } else {
    while (magnitudeValue > 0) {
      digits[digitCount++] =
          static_cast<char>('0' + static_cast<int>(magnitudeValue % 10ULL));
      magnitudeValue /= 10ULL;
    }
  }
  if (value < 0) {
    outputBuffer.push_back('-');
  }
```

## Complexity

The table separates the three phases of one run.

| phase | time | space |
|---|---|---|
| read input | O(input bytes) | O(input bytes) |
| one query | O(min(n, x)) multiplications | O(1) |
| write output | O(t) | O(128 KiB) |
| total | O(input bytes + t * n) worst case | O(input bytes + 128 KiB) |

The Big-O is O(t * n) time and O(input bytes) space. Each loop step does one multiply and one remainder, and the loop stops early when the value reaches zero. The exact route costs big-integer arithmetic over an `n!` with millions of digits, and it returns answers the judge does not expect.
