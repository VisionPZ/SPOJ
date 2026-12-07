# IOPC1204 — A function over factors (SPOJ)

<https://www.spoj.com/problems/IOPC1204/>

## Problem

For each threshold X, find the smallest natural number N whose divisor sum exceeds X in absolute value. The sum is f(N) = Σ d·μ(d) over the positive divisors d of N. Only the distinct primes of N survive, so f(N) = ∏(1−p) and |f(N)| = ∏(p−1).

Input starts with the test count T. Each of the next T lines holds one integer X. Output one integer N per line.

| item | bound |
|---|---|
| test cases T | up to 1000 |
| threshold X | 0 to 10^12 |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
2
1
2
```

Sample output:

```
3
5
```

## Idea

A prime N offers the factor N−1 inside its absolute divisor sum. No smaller number of the same size can offer more, because a composite N splits N−1 into smaller pieces. So the answer is the first prime above X+1, with one exception: X = 0 answers 1, because |f(1)| = 1.

One case costs a walk over the odd candidates after X+1 until the first prime appears, and each candidate gets a deterministic Miller–Rabin test.

The cost line is O(g·log X) modular multiplications per case, where g is the prime gap after X+1. Space is O(1) beyond the input and output buffers.

## Why It Works

1. The divisor sum is multiplicative, so f(N) = ∏(1−p) over the distinct primes dividing N.
2. Absolute values give |f(N)| = ∏(p−1), and N = 1 gives |f(1)| = 1.
3. A prime P passes exactly when P−1 > X, which is P > X+1.
4. For a composite N, let q be the largest prime factor and M = N/q ≥ 2. The value |f(N)| is at most (q−1) times the product over the distinct primes of M, and that product is at most M−1, so |f(N)| ≤ (q−1)(M−1) = N − q − M + 1.
5. Since q + M ≥ 2√N, every composite N has |f(N)| ≤ N − 2√N + 1.
6. Let P be the first prime above X+1 and let G be the gap that ends at P, so X ≥ P − G. A composite N below P has |f(N)| ≤ P − 2√N. The largest gap below 10^12 is 540, and 2√N > 540 once N > 72900, so |f(N)| < P − 540 ≤ X and the composite fails.
7. A sieve over N up to 200003 checks the range below that threshold directly. Both checks agree with the prime rule.

| term | meaning |
|---|---|
| `threshold` | the input value X |
| `smallestAnswer` | returns the smallest N that passes |
| `candidate` | an odd number tested for primality |
| `testCount` | the number of thresholds T |
| `isPrime` | deterministic Miller–Rabin over seven witnesses |
| `powerModulo` | modular exponentiation |
| `multiplyModulo` | product modulo a value through `unsigned __int128` |
| `nextInteger` | scanner over the raw input bytes |
| `appendNumber` | writer that fills the output block |

The witness set {2, 325, 9375, 28178, 450775, 9780504, 1795265022} is deterministic for every 64-bit input. The wide product removes the overflow risk of a 64-bit split.

Example walk through the sample. For X = 1 the candidate list starts at 3, `isPrime` accepts 3, and |f(3)| = 2 > 1, so the answer is 3. For X = 2 the candidate 3 gives |f(3)| = 2, which is not above 2, so the scan moves to 5, and |f(5)| = 4 > 2. The answers are 3 and 5.

The first thresholds give this table:

| X | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| answer | 1 | 3 | 5 | 5 | 7 | 7 | 11 | 11 | 11 | 11 | 13 | 13 | 17 |

## Code

**Input.** The reader loads stdin into a growing byte buffer, and the scanner reads unsigned integers from it. Boundaries between values may be any non-digit bytes.

```cpp
void loadInput() {
  inputCapacity = 1u << 16;
  inputData = static_cast<char *>(std::malloc(inputCapacity));
  while (true) {
    if (inputBytes == inputCapacity) {
      inputCapacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, inputCapacity));
    }
    size_t received =
        std::fread(inputData + inputBytes, 1, inputCapacity - inputBytes, stdin);
    inputBytes += received;
    if (received == 0) {
      break;
    }
  }
}

uint64_t nextInteger() {
  while (scanPosition < inputBytes &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    ++scanPosition;
  }
  uint64_t value = 0;
  while (scanPosition < inputBytes && inputData[scanPosition] >= '0' &&
         inputData[scanPosition] <= '9') {
    value = value * 10 + static_cast<uint64_t>(inputData[scanPosition] - '0');
    ++scanPosition;
  }
  return value;
}
```

**Output.** Answers collect in a 128 KiB block and leave in bulk, so the program never formats a value through a heap string.

```cpp
void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBlock, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void appendNumber(uint64_t value) {
  if (outputLength + 24 > outputBlockBytes) {
    flushOutput();
  }
  char digits[24];
  int digitCount = 0;
  do {
    digits[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  } while (value != 0);
  while (digitCount > 0) {
    --digitCount;
    outputBlock[outputLength] = digits[digitCount];
    ++outputLength;
  }
  outputBlock[outputLength] = '\n';
  ++outputLength;
}
```

**Modular arithmetic.** The product of two `uint64_t` values reaches 128 bits, and the wide type keeps the remainder exact.

```cpp
uint64_t multiplyModulo(uint64_t leftValue, uint64_t rightValue,
                        uint64_t modulus) {
  return static_cast<uint64_t>(
      static_cast<unsigned __int128>(leftValue) * rightValue % modulus);
}

uint64_t powerModulo(uint64_t baseValue, uint64_t exponent, uint64_t modulus) {
  uint64_t result = 1;
  uint64_t current = baseValue % modulus;
  while (exponent != 0) {
    if ((exponent & 1) != 0) {
      result = multiplyModulo(result, current, modulus);
    }
    current = multiplyModulo(current, current, modulus);
    exponent >>= 1;
  }
  return result;
}
```

**Primality.** Twelve small primes reject most composites with a single division, and seven witnesses finish the test.

```cpp
bool isPrime(uint64_t candidate) {
  static const uint64_t smallPrimes[12] = {2,  3,  5,  7,  11, 13,
                                           17, 19, 23, 29, 31, 37};
  for (uint64_t primeValue : smallPrimes) {
    if (candidate == primeValue) {
      return true;
    }
    if (candidate % primeValue == 0) {
      return false;
    }
  }
  uint64_t oddPart = candidate - 1;
  int powerOfTwo = 0;
  while ((oddPart & 1) == 0) {
    oddPart >>= 1;
    ++powerOfTwo;
  }
  static const uint64_t witnessValues[7] = {2,       325,     9375,   28178,
                                            450775,  9780504, 1795265022};
  for (uint64_t witness : witnessValues) {
    if (witness % candidate == 0) {
      continue;
    }
    uint64_t observed = powerModulo(witness, oddPart, candidate);
    if (observed == 1 || observed == candidate - 1) {
      continue;
    }
    bool composite = true;
    for (int round = 1; round < powerOfTwo; ++round) {
      observed = multiplyModulo(observed, observed, candidate);
      if (observed == candidate - 1) {
        composite = false;
        break;
      }
    }
    if (composite) {
      return false;
    }
  }
  return true;
}
```

**Search and main loop.** Each threshold picks the first odd number above X+1 and advances until a prime appears.

```cpp
uint64_t smallestAnswer(uint64_t threshold) {
  if (threshold == 0) {
    return 1;
  }
  uint64_t candidate = threshold + 2;
  if ((candidate & 1) == 0) {
    ++candidate;
  }
  while (!isPrime(candidate)) {
    candidate += 2;
  }
  return candidate;
}

}

int main() {
  loadInput();
  uint64_t testCount = nextInteger();
  for (uint64_t index = 0; index < testCount; ++index) {
    appendNumber(smallestAnswer(nextInteger()));
  }
  flushOutput();
  return 0;
}
```

The zero branch owns the single case where 1 is the answer. Every later candidate is odd, which removes half of the primality tests.

## Complexity

| phase | time | space |
|---|---|---|
| read | one pass over T thresholds | one growing byte buffer |
| primality | O(g·log X) word products per case | constant arrays |
| write | one block write per 128 KiB | one block buffer |

| measure | Big O |
|---|---|
| time per case | O(g·log X) |
| time for all cases | O(T·g·log X) |
| space | O(1) beyond buffers |

The largest prime gap below 10^12 is 540, so each case tests at most 270 odd candidates. A trial division of every candidate would cost O(√X) per number, which is far slower than the witness test.
