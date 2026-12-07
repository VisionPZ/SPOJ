# NUMTHEO01 — Mad Mod (SPOJ)
<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

A query gives an index `n` and a modulus `x`. It asks for `n!`, the product of every whole number from 1 to `n`, reduced modulo `x`. The judge accepts several queries in one file and wants one remainder per line.

Input holds `t` on the first line. Each of the next `t` lines holds `n` then `x`. Output holds one remainder per line, in query order. A non-positive index returns 0 under the judged convention. A modulus below 2, or an index at least as large as the modulus, returns 0 as well.

Notation: `t` is the query count, `n` the factorial index, and `x` the modulus. Also, `p` is an odd factor, `k` the exponent of two in `x`, `n!` the factorial, and `R` the scaling value 2^64 mod p. Powers such as 2^k, 2^63, 2^64, and 10^15 use a caret.

Each query stays inside these bounds.

| item | bound |
|---|---|
| queries `t` | 1 to 15 |
| index `n` | 0 to 8388699 |
| modulus `x` | 1 to 999999999999999 |
| judge limit | 4000 ms, 1536 MB |

A product of two legal remainders reaches about 8 * 10^21, which is above 2^63, so the program must widen or split that product.

The sample below is the exact judge sample.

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

The second answer is 10! mod 231 = 21.

## Idea

Split the modulus into two coins, one odd and one a power of two. Solve each part in its own currency, then exchange both answers back through a fixed rate.

Every modulus factors as x = 2^k * p, where `p` is odd. The power-of-two part needs only a bitmask, because n! modulo 2^k is the low `k` bits of the running product. The odd part uses Montgomery multiplication. It stores each number scaled by a power of two and replaces division with a multiply and a high-half add. The two remainders then meet through the Chinese Remainder Theorem, which rebuilds the unique answer modulo `x`.

A till with two drawers makes a fair comparison. One drawer holds powers of two and one holds odd change. Count each drawer with its own rule, then combine the totals once at the end.

The guard sits in front, and it returns 0 for an index of 0 or less under the judged convention. A modulus below 2 also returns 0, so the pair (0, 1) gives 0, the same as (1, 1). An index at least as large as the modulus returns 0, because then `x` divides `n!`.

Each query costs O(n) multiply-add steps on the odd part and O(k) masking steps on the even part. A direct product would overflow 64 bits near 10^15, and a big-integer factorial would carry millions of digits.

The takeaway: split the modulus, reduce each part in its own arithmetic, and glue the results with the Chinese Remainder Theorem.

## Why It Works

1. A reference seeds its running product from `n`, so an index of 0 or less returns 0, and the pair (0, 1) returns 0.
2. For a positive index, a modulus of 1 returns 0. A non-positive modulus returns 0 too, which keeps the pair (1, 1) at 0.
3. If `n` is at least `x`, then `x` divides `n!`, so the remainder is 0.
4. Every modulus splits as 2^k * `p` with `p` odd, and the two factors are coprime.
5. The even part keeps the low `k` bits of a product, which equal that product modulo 2^k. This works because 2^k divides 2^64 for every `k` up to 63.
6. Montgomery form stores a value `a` as a times `R` modulo `p`, with `R` equal to 2^64 mod p. A Montgomery multiply returns the stored form of the product.
7. The low 64 bits of a stored product cancel against a wrap factor, the negated inverse of `p` modulo 2^64. The two high halves then give the stored result after one conditional subtract.
8. The CRT step sets `halfInverse` to (p + 1) / 2, the inverse of 2 modulo `p`. Its power `powerInverse` is the inverse of 2^k modulo `p`.
9. The `multiplier` carries the odd answer onto the even grid. The value `evenRemainder` plus 2^k times `multiplier` is the unique answer below `x`.
10. A zero running product stays zero, so each loop stops at the first zero and saves the rest of its work.

The program uses these names.

| name | meaning |
|---|---|
| `factorialIndex` | the upper factor n |
| `modulusValue` | the divisor x |
| `limitIndex` | n as an unsigned value, used in the loops |
| `divisor` | x as an unsigned value |
| `oddPart` | the odd factor p |
| `powerOfTwo` | the factor 2^k |
| `twoCount` | the exponent k |
| `evenRemainder` | n! modulo 2^k |
| `oddRemainder` | n! modulo p |
| `halfInverse` | the inverse of 2 modulo p |
| `powerInverse` | the inverse of 2^k modulo p |
| `reducedEven` | `evenRemainder` modulo p |
| `difference` | the odd gap, reduced modulo p |
| `multiplier` | how many copies of 2^k the answer needs |
| `inverseNegated` | the negated inverse of p modulo 2^64, the Montgomery cancel factor |
| `oneMont` | R modulo p, the stored form of 1 |
| `runningMont` | the stored running product |
| `factorMont` | the stored current factor |
| `lowMask` | 2^k - 1, the keep mask for the even part |
| `inputData` | the whole input, read once |
| `scanPos` | the read position inside `inputData` |
| `outputBuffer` | the pending output block |
| `flushBlockBytes` | the output block size, 128 KiB |

Every name holds one arithmetic role, so the code and the proof speak the same language.

The query 6 88 shows both paths. Here 6! = 720 and 88 = 8 * 11, so `k` is 3 and `p` is 11. The even part gives 720 mod 8 = 0. The odd part runs the Montgomery loop below, where every stored value is scaled by `R` = 2^64 mod 11 = 5.

| factor | `factorMont` | `runningMont` | running value modulo 11 |
|---|---|---|---|
| 2 | 10 | 10 | 2 |
| 3 | 4 | 8 | 6 |
| 4 | 9 | 10 | 2 |
| 5 | 3 | 6 | 10 |
| 6 | 8 | 3 | 5 |

The final multiply by 1 returns 5, so `oddRemainder` is 5.

The CRT step then gives `halfInverse` = 6, `powerInverse` = 6^3 mod 11 = 7, and `difference` = 5. The `multiplier` is 5 * 7 mod 11 = 2. The answer is 0 + 8 * 2 = 16. The sample query 10 231 follows the plain chain 1, 2, 6, 24, 120, 27, 189, 126, 210, 21.

## Code

**Input reader.** One bulk read pulls the whole stream into a byte string.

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

The stream is touched once, so the scanner pays no further read cost. Memory holds the input twice at most. Each chunk is 64 KiB.

**Signed scanner.** Blank lines, spaces, and tabs are skipped, and a minus sign is accepted.

```cpp
static bool nextSignedInteger(const std::string &inputData, size_t &scanPos,
                              int64_t &value) {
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
  uint64_t magnitudeValue = 0;
  while (scanPos < inputData.size() && inputData[scanPos] >= '0' &&
         inputData[scanPos] <= '9') {
    magnitudeValue =
        magnitudeValue * 10ULL + static_cast<uint64_t>(inputData[scanPos] - '0');
    scanPos++;
  }
  value = negativeValue ? -static_cast<int64_t>(magnitudeValue)
                        : static_cast<int64_t>(magnitudeValue);
  return true;
}
```

The scan stops at the input end, so a missing trailing newline is safe. A returned false ends the outer block cleanly. The cost is one pass over the bytes.

**Output writer.** Digits are written to one buffer and flushed in blocks.

```cpp
static void appendUnsignedInteger(std::string &outputBuffer, uint64_t value) {
  char digits[24];
  int digitCount = 0;
  if (value == 0ULL) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0ULL) {
      digits[digitCount++] =
          static_cast<char>('0' + static_cast<int>(value % 10ULL));
      value /= 10ULL;
    }
  }
  while (digitCount > 0) {
    outputBuffer.push_back(digits[--digitCount]);
  }
  outputBuffer.push_back('\n');
  if (outputBuffer.size() >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
```

A block flush costs one stream call per 128 KiB. The digit buffer holds 20 digits with room to spare. Answers are unsigned, so the writer needs no sign branch.

**Montgomery cancel factor.** Newton doubling builds the negated inverse of the odd modulus.

```cpp
static uint64_t negatedOddInverse(uint64_t oddModulus) {
  uint64_t inverse = oddModulus;
  for (int round = 0; round < 6; round++) {
    inverse *= 2ULL - oddModulus * inverse;
  }
  return 0ULL - inverse;
}
```

Six rounds take the correct bits from 1 to 128, so 64 bits are covered. The start value is correct modulo 2 because the modulus is odd. All arithmetic wraps modulo 2^64, which is the ring the later cancel step needs.

**Montgomery multiply.** One stored product becomes one stored result without a division.

```cpp
static uint64_t montgomeryMultiply(uint64_t leftVal, uint64_t rightVal,
                                   uint64_t oddModulus,
                                   uint64_t inverseNegated) {
  unsigned __int128 product = static_cast<unsigned __int128>(leftVal) * rightVal;
  uint64_t lowPart = static_cast<uint64_t>(product);
  uint64_t wrapFactor = lowPart * inverseNegated;
  unsigned __int128 cancelProduct =
      static_cast<unsigned __int128>(wrapFactor) * oddModulus;
  uint64_t reduced = static_cast<uint64_t>(product >> 64) +
                     static_cast<uint64_t>(cancelProduct >> 64) +
                     (lowPart != 0ULL ? 1ULL : 0ULL);
  return reduced >= oddModulus ? reduced - oddModulus : reduced;
}
```

The low 64 bits of the product cancel against the low 64 bits of the wrap product. The carry term is 1 only when the low part is nonzero. One conditional subtract finishes the reduction.

**Odd factorial.** Every factor advances the stored running product by one Montgomery step.

```cpp
static uint64_t oddFactorialRemainder(uint64_t limitIndex, uint64_t oddModulus) {
  if (limitIndex <= 1ULL) {
    return 1ULL;
  }
  uint64_t inverseNegated = negatedOddInverse(oddModulus);
  uint64_t oneMont =
      static_cast<uint64_t>((static_cast<unsigned __int128>(1) << 64) % oddModulus);
  uint64_t runningMont = oneMont;
  uint64_t factorMont = oneMont + oneMont;
  if (factorMont >= oddModulus) {
    factorMont -= oddModulus;
  }
  for (uint64_t factor = 2ULL; factor <= limitIndex; factor++) {
    runningMont =
        montgomeryMultiply(runningMont, factorMont, oddModulus, inverseNegated);
    if (runningMont == 0ULL) {
      return 0ULL;
    }
    factorMont += oneMont;
    if (factorMont >= oddModulus) {
      factorMont -= oddModulus;
    }
  }
  return montgomeryMultiply(runningMont, 1ULL, oddModulus, inverseNegated);
}
```

The factor advances by adding `oneMont`, which is cheaper than another multiply. A zero result ends the loop at once. The last multiply by 1 leaves Montgomery form and returns the plain remainder.

**Power-of-two factorial.** The even part keeps only the low `k` bits of each product.

```cpp
static uint64_t twoPowerRemainder(uint64_t limitIndex, uint64_t powerOfTwo) {
  uint64_t lowMask = powerOfTwo - 1ULL;
  uint64_t productValue = 1ULL;
  for (uint64_t factor = 2ULL; factor <= limitIndex; factor++) {
    productValue = (productValue * factor) & lowMask;
    if (productValue == 0ULL) {
      break;
    }
  }
  return productValue;
}
```

A mask after a wrapping 64-bit multiply is exact because 2^k divides 2^64. The loop stops as soon as the mask returns zero. That happens early for a large `k`.

**Split and Chinese Remainder Theorem.** The odd and even remainders combine into one answer below the modulus.

```cpp
static uint64_t factorialRemainder(int64_t factorialIndex, int64_t modulusValue) {
  if (modulusValue <= 0 || factorialIndex <= 0) {
    return 0ULL;
  }
  uint64_t limitIndex = static_cast<uint64_t>(factorialIndex);
  uint64_t divisor = static_cast<uint64_t>(modulusValue);
  if (divisor == 1ULL || limitIndex >= divisor) {
    return 0ULL;
  }
  uint64_t oddPart = divisor;
  uint64_t powerOfTwo = 1ULL;
  int twoCount = 0;
  while ((oddPart & 1ULL) == 0ULL) {
    oddPart >>= 1;
    powerOfTwo <<= 1;
    twoCount++;
  }
  if (twoCount == 0) {
    return oddFactorialRemainder(limitIndex, oddPart);
  }
  uint64_t evenRemainder = twoPowerRemainder(limitIndex, powerOfTwo);
  if (oddPart == 1ULL) {
    return evenRemainder;
  }
  uint64_t oddRemainder =
      (limitIndex >= oddPart) ? 0ULL : oddFactorialRemainder(limitIndex, oddPart);
  uint64_t halfInverse = (oddPart + 1ULL) >> 1;
  uint64_t powerInverse = 1ULL;
  uint64_t baseValue = halfInverse;
  int exponent = twoCount;
  while (exponent > 0) {
    if (exponent & 1) {
      powerInverse = static_cast<uint64_t>(
          (static_cast<unsigned __int128>(powerInverse) * baseValue) % oddPart);
    }
    baseValue = static_cast<uint64_t>(
        (static_cast<unsigned __int128>(baseValue) * baseValue) % oddPart);
    exponent >>= 1;
  }
  uint64_t reducedEven = evenRemainder % oddPart;
  uint64_t difference =
      (oddRemainder >= reducedEven) ? (oddRemainder - reducedEven)
                                   : (oddPart - (reducedEven - oddRemainder));
  uint64_t multiplier = static_cast<uint64_t>(
      (static_cast<unsigned __int128>(difference) * powerInverse) % oddPart);
  return evenRemainder + powerOfTwo * multiplier;
}
```

The edge checks run first, so a non-positive index and a non-positive modulus cost nothing. A pure power of two leaves through the even branch. The exponent loop runs O(log k) times.

**Query loop.** Each block of queries is read until the input ends.

```cpp
  size_t scanPos = 0;
  int64_t queryCount = 0;
  int64_t factorialIndex = 0;
  int64_t modulusValue = 0;
  while (nextSignedInteger(inputData, scanPos, queryCount)) {
    for (int64_t queryIndex = 0; queryIndex < queryCount; queryIndex++) {
      if (!nextSignedInteger(inputData, scanPos, factorialIndex)) {
        break;
      }
      if (!nextSignedInteger(inputData, scanPos, modulusValue)) {
        break;
      }
      appendUnsignedInteger(outputBuffer,
                            factorialRemainder(factorialIndex, modulusValue));
    }
  }
```

The outer loop accepts more than one `t` block in the same file. Each inner query answers the current pair. A short final pair ends the block instead of failing.

## Complexity

Each phase costs what the table says.

| phase | time | space |
|---|---|---|
| read input | O(input bytes) | O(input bytes) |
| odd factorial loop | O(n) multiply-adds | O(1) |
| power-of-two loop | O(k) masks, at most O(n) | O(1) |
| CRT glue | O(log k) | O(1) |
| write output | O(t) | O(128 KiB) |
| total | O(input bytes + t * n) | O(input bytes + 128 KiB) |

The total bound below collects the same facts in one place.

| quantity | bound |
|---|---|
| time | O(t * n), since every query walks at most `n` factors |
| space | O(input bytes), plus the fixed output block |
| largest legal query | 8388699 factors, about 8400000 steps |

Every step stays in 64-bit arithmetic except one 128-bit product and its compare.

A plain big-integer factorial carries about n log n bits, which means millions of digits for the largest index. The split keeps every operand below 10^15, so the whole run stays inside the time limit with room to spare.

The takeaway: the two-part reduction turns a big-number problem into a linear scan of 64-bit steps.
