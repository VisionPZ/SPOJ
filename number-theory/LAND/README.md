# LAND — Subdividing a Land (SPOJ)

<https://www.spoj.com/problems/LAND/>

## Problem

Each case asks for the square complex that its equal square blocks fill to at most half, with the least leftover.

Read block counts until a line holding 0. For each count *n*, pick two positive integers: *a* for the complex side and *b* for each of the *n* block sides. The blocks must take at most half of the complex, which is *n*·*b*² ≤ *a*²/2.

Among the pairs that obey the rule, minimize the leftover *a*² − 2·*n*·*b*². Break ties by the smaller *a*, then the smaller *b*. Print one line per case: the word Case, the case number from one, a colon, then *a* and *b*.

Bounds:

| item | bound |
|---|---|
| block count *n* | 1 to 10000 |
| side lengths | up to 148 decimal digits, so a 64-bit integer overflows |
| judge limit | 2484 ms, 1536 MB |

The second row is the trap: exact 64-bit arithmetic overflows.

Sample input:

```
1
2
0
```

Sample output:

```
Case 1: 3 2
Case 2: 2 1
```

Cost for an expert: one continued fraction of √(2·*n*) per case, then its convergents in exact big-integer arithmetic. That is at most 300 steps on numbers of at most 148 digits, with constant memory per case.

## Idea

The leftover is like the gap after tiling a square with smaller tiles: it can reach zero, and otherwise you want the thinnest gap.

The rule fixes the leftover. Write *d* = *a*² − 2·*n*·*b*². The packing rule says *d* ≥ 0, and *d* is an integer.

When 2·*n* is a perfect square, *d* is 0 at *a* = √(2·*n*) and *b* = 1. No smaller *a* fills the complex exactly.

Otherwise *d* ≥ 1, and 1 is always reachable. The equation *a*² − 2·*n*·*b*² = 1 is Pell's equation, and it is solvable for every non-square coefficient. Its smallest solution, the fundamental solution, is the answer.

Continued fractions find that solution without a search. Expand √(2·*n*) as a whole part plus a repeating block of partial quotients, and call the block length the period. Build the convergents, which are the best rational approximations.

Stop at the first convergent that solves the equation. That index is period − 1 for an even period and 2·period − 1 for an odd period.

The coefficient 2·*n* is at most 20000, so each partial quotient is at most 282. A recurrence step multiplies a convergent by that small factor and adds the one before it.

The convergents grow past 64 bits: the answer for *n* = 9587 has 148 digits. The code therefore carries its own base-10⁹ integer type.

A scan over *b* fails near 10000, where the answer has more than a hundred digits.

A script check for *n* = 5 gives 2·*n* = 10 and √10 = 3.1623…, whose expansion is 3 followed by 6, 6, 6, …. The period is 1, odd, so the answer sits at index 2·1 − 1 = 1. The convergents are 3/1 and 19/6, and 19² − 10·6² = 361 − 360 = 1, so the case prints 19 and 6.

The code names:

| name | meaning |
|---|---|
| `doubledArea` | 2·*n*, the coefficient of the equation |
| `rootArea` | integer part of the square root of `doubledArea` |
| `periodLength` | number of partial quotients in one period |
| `neededTermCount` | convergents to build, doubled when the period is odd |

Each name states its role, so the solver reads like the math.

## Why It Works

1. The leftover *a*² − 2·*n*·*b*² is a non-negative integer, so its least value is 0 or 1.
2. If 2·*n* is a square, the pair (√(2·*n*), 1) reaches 0, and a smaller *a* cannot fill the complex.
3. If 2·*n* is not a square, Pell's equation has a solution, so the least leftover is 1.
4. The fundamental solution has the smallest *a* of all solutions, so the tie-break selects it with no extra work.
5. An even period reaches a solution one step before the block ends. An odd period needs a second pass, hence twice the length.
6. Every multiplier is at most 282, so each step costs time in proportion to the current digit count. Nothing larger than the answer itself is ever formed.

## Code

**Bounds and the big integer.** The type stores at most 28 limbs of nine decimal digits, which is 252 digits and covers the worst answer twice over. Only two operations are needed: scale by a small factor, and add.

```cpp
constexpr uint32_t decimalBase = 1000000000u;
constexpr uint32_t limbCapacity = 28;
constexpr uint32_t quotientCapacity = 768;
constexpr uint32_t cacheLimit = 10000;
constexpr size_t blockCapacity = 1u << 17;

struct BigUint {
  uint32_t limbs[limbCapacity];
  uint32_t length;

  void assign(uint32_t value) {
    limbs[0] = value;
    length = 1;
  }

  void copyFrom(const BigUint &source) {
    length = source.length;
    for (uint32_t index = 0; index < length; ++index) {
      limbs[index] = source.limbs[index];
    }
  }

  void multiplyBySmall(uint32_t factor) {
    uint64_t carry = 0;
    for (uint32_t index = 0; index < length; ++index) {
      uint64_t product = static_cast<uint64_t>(limbs[index]) * factor + carry;
      limbs[index] = static_cast<uint32_t>(product % decimalBase);
      carry = product / decimalBase;
    }
    while (carry != 0) {
      limbs[length] = static_cast<uint32_t>(carry % decimalBase);
      ++length;
      carry /= decimalBase;
    }
  }

  void addOther(const BigUint &other) {
    uint32_t limit = length > other.length ? length : other.length;
    uint64_t carry = 0;
    for (uint32_t index = 0; index < limit; ++index) {
      uint64_t sum = carry;
      if (index < length) {
        sum += limbs[index];
      }
      if (index < other.length) {
        sum += other.limbs[index];
      }
      if (sum >= decimalBase) {
        limbs[index] = static_cast<uint32_t>(sum - decimalBase);
        carry = 1;
      } else {
        limbs[index] = static_cast<uint32_t>(sum);
        carry = 0;
      }
    }
    length = limit;
    if (carry != 0) {
      limbs[length] = static_cast<uint32_t>(carry);
      ++length;
    }
  }
};
```

**Square root and decimal output.** `extractRoot` starts from a Newton guess and repairs it with two integer loops, so the result is exact at every size. `writeDecimal` prints the top limb without padding and every lower limb with nine digits.

```cpp
uint32_t writeDecimal(const BigUint &value, char *target) {
  uint32_t position = 0;
  char digits[12];
  uint32_t digitCount = 0;
  uint32_t top = value.limbs[value.length - 1];
  do {
    digits[digitCount] = static_cast<char>('0' + top % 10);
    top /= 10;
    ++digitCount;
  } while (top != 0);
  while (digitCount > 0) {
    --digitCount;
    target[position] = digits[digitCount];
    ++position;
  }
  for (uint32_t index = value.length - 1; index > 0; --index) {
    uint32_t group = value.limbs[index - 1];
    for (uint32_t slot = 9; slot > 0; --slot) {
      target[position + slot - 1] = static_cast<char>('0' + group % 10);
      group /= 10;
    }
    position += 9;
  }
  return position;
}

bool extractRoot(uint32_t value, uint32_t &root) {
  uint32_t guess = value;
  while (true) {
    uint32_t next = static_cast<uint32_t>(
        (static_cast<uint64_t>(guess) + value / guess) / 2);
    if (next >= guess) {
      break;
    }
    guess = next;
  }
  while (static_cast<uint64_t>(guess) * guess > value) {
    --guess;
  }
  while (static_cast<uint64_t>(guess + 1) * (guess + 1) <= value) {
    ++guess;
  }
  root = guess;
  return static_cast<uint64_t>(guess) * guess == value;
}
```

**Period helpers.** `periodicQuotient` serves the block again when an odd period needs a second pass. `CachedAnswer` holds one solved pair.

```cpp
uint32_t periodicQuotient(const uint32_t *quotients, uint32_t periodLength,
                          uint32_t termIndex) {
  if (termIndex <= periodLength) {
    return quotients[termIndex];
  }
  return quotients[(termIndex - 1) % periodLength + 1];
}

struct CachedAnswer {
  BigUint sideLength;
  BigUint blockSide;
  uint8_t known;
};
```

**The Pell solver.** `solveCase` answers the square case at once. Otherwise it expands the period into `quotients`, sets `neededTermCount`, and runs the convergent recurrence over `numeratorBack1`, `numeratorBack2` and the two denominator buffers.

```cpp
void solveCase(uint32_t blockCount, BigUint &sideLength, BigUint &blockSide) {
  uint32_t doubledArea = 2 * blockCount;
  uint32_t rootArea = 0;
  if (extractRoot(doubledArea, rootArea)) {
    sideLength.assign(rootArea);
    blockSide.assign(1);
    return;
  }

  uint32_t quotients[quotientCapacity];
  quotients[0] = rootArea;
  uint32_t periodLength = 0;
  uint32_t partialNumerator = 0;
  uint32_t partialDenominator = 1;
  uint32_t partialQuotient = rootArea;
  while (true) {
    partialNumerator = partialDenominator * partialQuotient - partialNumerator;
    partialDenominator =
        (doubledArea - partialNumerator * partialNumerator) / partialDenominator;
    partialQuotient = (rootArea + partialNumerator) / partialDenominator;
    ++periodLength;
    quotients[periodLength] = partialQuotient;
    if (partialQuotient == 2 * rootArea) {
      break;
    }
  }

  uint32_t neededTermCount =
      periodLength % 2 == 0 ? periodLength : 2 * periodLength;

  BigUint numeratorBack2;
  BigUint numeratorBack1;
  BigUint denominatorBack2;
  BigUint denominatorBack1;
  BigUint nextNumerator;
  BigUint nextDenominator;
  numeratorBack2.assign(0);
  numeratorBack1.assign(1);
  denominatorBack2.assign(1);
  denominatorBack1.assign(0);

  for (uint32_t termIndex = 0; termIndex < neededTermCount; ++termIndex) {
    uint32_t quotient = periodicQuotient(quotients, periodLength, termIndex);
    nextNumerator.copyFrom(numeratorBack1);
    nextNumerator.multiplyBySmall(quotient);
    nextNumerator.addOther(numeratorBack2);
    nextDenominator.copyFrom(denominatorBack1);
    nextDenominator.multiplyBySmall(quotient);
    nextDenominator.addOther(denominatorBack2);
    numeratorBack2.copyFrom(numeratorBack1);
    numeratorBack1.copyFrom(nextNumerator);
    denominatorBack2.copyFrom(denominatorBack1);
    denominatorBack1.copyFrom(nextDenominator);
  }

  sideLength.copyFrom(numeratorBack1);
  blockSide.copyFrom(denominatorBack1);
}
```

**The answer cache.** Block counts repeat in real inputs, so `obtainAnswer` keeps one solved pair per count up to `cacheLimit` and computes only unseen counts.

```cpp
void obtainAnswer(uint32_t blockCount, BigUint &sideLength, BigUint &blockSide,
                  CachedAnswer *cache) {
  if (blockCount <= cacheLimit) {
    CachedAnswer &slot = cache[blockCount];
    if (slot.known == 0) {
      solveCase(blockCount, slot.sideLength, slot.blockSide);
      slot.known = 1;
    }
    sideLength.copyFrom(slot.sideLength);
    blockSide.copyFrom(slot.blockSide);
    return;
  }
  solveCase(blockCount, sideLength, blockSide);
}
```

**Byte output.** `appendLiteral` copies a fixed word into the buffer. `appendUnsigned` writes the case number without a library call.

```cpp
void appendLiteral(char *target, size_t &position, const char *text) {
  while (*text != '\0') {
    target[position] = *text;
    ++position;
    ++text;
  }
}

void appendUnsigned(char *target, size_t &position, uint32_t value) {
  char digits[12];
  uint32_t digitCount = 0;
  do {
    digits[digitCount] = static_cast<char>('0' + value % 10);
    value /= 10;
    ++digitCount;
  } while (value != 0);
  while (digitCount > 0) {
    --digitCount;
    target[position] = digits[digitCount];
    ++position;
  }
}
```

**Input and the main loop.** The read grows `input` in chunks of `blockCapacity`, so time stays linear in the file size. The scan skips every non-digit byte, which covers spaces, tabs, CRLF and blank lines.

The loop stops at a 0 count or at end of file. Each line is flushed before the buffer runs out of room.

```cpp
int main() {
  std::vector<char> input;
  input.reserve(blockCapacity);
  {
    char chunk[blockCapacity];
    size_t received = 0;
    while ((received = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
      input.insert(input.end(), chunk, chunk + received);
    }
  }
  if (input.empty()) {
    return 0;
  }

  static char outputBuffer[blockCapacity];
  static CachedAnswer answerCache[cacheLimit + 1];
  size_t outputLength = 0;
  size_t inputLength = input.size();
  size_t scanPosition = 0;
  uint32_t caseNumber = 1;
  BigUint sideLength;
  BigUint blockSide;

  while (scanPosition < inputLength) {
    while (scanPosition < inputLength &&
           (input[scanPosition] < '0' || input[scanPosition] > '9')) {
      ++scanPosition;
    }
    if (scanPosition >= inputLength) {
      break;
    }
    uint32_t blockCount = 0;
    while (scanPosition < inputLength && input[scanPosition] >= '0' &&
           input[scanPosition] <= '9') {
      blockCount = blockCount * 10 +
                   static_cast<uint32_t>(input[scanPosition] - '0');
      ++scanPosition;
    }
    if (blockCount == 0) {
      break;
    }
    if (outputLength + 512 > blockCapacity) {
      std::fwrite(outputBuffer, 1, outputLength, stdout);
      outputLength = 0;
    }
    obtainAnswer(blockCount, sideLength, blockSide, answerCache);
    appendLiteral(outputBuffer, outputLength, "Case ");
    appendUnsigned(outputBuffer, outputLength, caseNumber);
    appendLiteral(outputBuffer, outputLength, ": ");
    outputLength += writeDecimal(sideLength, outputBuffer + outputLength);
    outputBuffer[outputLength] = ' ';
    ++outputLength;
    outputLength += writeDecimal(blockSide, outputBuffer + outputLength);
    outputBuffer[outputLength] = '\n';
    ++outputLength;
    ++caseNumber;
  }

  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
  }
  return 0;
}
```

## Complexity

One case costs at most 300 convergent steps, and each step touches at most 28 limbs.

| measure | cost |
|---|---|
| time per case | O(*L*) steps, where *L* ≤ 300 is the period length |
| time for *k* cases | O(*k*·*L*), with one solve per distinct block count |
| arithmetic | O(*L*·*D*) digit operations, *D* ≤ 148 digits |
| space | O(*N*) bytes for the input, plus a fixed 2.3 MB cache |
| input | one linear pass over the bytes |
| output | one buffered pass over the lines |

The period grows slowly, so cases stay small. A fixed reserve of limbs keeps the solver free of allocation.

The same bounds in Big-O form:

| measure | Big O |
|---|---|
| time | O(*k*·*L*·*D*) |
| space | O(*N*), where *N* is the input size |

A scan over *b* would take about as many steps as the answer has values, which passes the time limit only for tiny inputs.
