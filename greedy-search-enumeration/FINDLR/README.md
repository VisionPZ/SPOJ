# FINDLR — Find Linear Recurrence (SPOJ)

<https://www.spoj.com/problems/FINDLR/>

## Problem

The input holds T cases. A case gives the order K, the modulus M, and the first 2K terms of an integer sequence that obeys an order-K linear recurrence modulo M. Report term number 2K of that sequence modulo M. The modulus can be composite.

Read it as: from 2K consecutive values, rebuild the unknown rule modulo a modulus that need not be prime, then move one step ahead.

Cost line for an expert: each case factors M, solves modulo each prime power of M, and glues the residues with the Chinese remainder theorem. A prime modulus costs O(K^2) through Berlekamp-Massey. A prime power with exponent above one costs O(K^3).

| item | bound |
|---|---|
| test cases T | 1 to 4000 |
| order K | 1 to 50 |
| modulus M | 1 to 2147483647 |
| known terms | 2K values from 0 to M-1 |
| judge limit | 5000 ms, 1536 MB |

Each input value fits in a signed 32-bit integer. A product of two residues can reach about 2^62, so the program multiplies in 64 bits.

Sample input:

```
6
1 16
4 8
1 10
4 8
2 64
13 21 34 55
2 27
13 21 7 1
3 1000000007
32 16 8 4 2 1
2 64
13 21 34 56
```

Sample output:

```
0
6
25
8
500000004
40
```

The sample mixes prime and composite moduli.

## Idea

Split M into its prime powers. Solve the problem modulo each prime power, then rebuild the answer modulo M.

For a prime p, each nonzero residue has an inverse. Berlekamp-Massey reads the 2K terms and finds the shortest rule that fits them, in O(K^2) operations. Applying that rule once gives the next term.

For a prime power p^e with e above one, a pivot can share the factor p with the modulus, so an inverse may not exist. The program writes the K equations that the unknown coefficients must satisfy and reduces them with a Smith-style elimination. At each step it finds the entry with the fewest factors p, swaps it into the pivot cell, and clears its row and its column. A pivot that holds p^d still works: divide p^d out of the pivot and out of the right side, then invert the remaining unit modulo p^(e-d).

The next term is the same for each coefficient vector that fits the given terms. The program exploits that freedom. It never builds the full change-of-variable matrix of the elimination; it keeps one vector, `predictionVector`, that maps a solved variable straight to the final term.

A small example for a general reader: K is 1, M is 10, and the terms are 4 and 8. The rule a(n) = c·a(n-1) needs 4c = 8 modulo 10, so c is 2 or 7. Both choices give a(2) = c·8 = 6 modulo 10. The rule is not unique, and the answer is.

A worked composite case from the sample: K is 2, M is 64, and the terms are 13, 21, 34, 55. The two equations are 21·c1 + 13·c2 = 34 and 34·c1 + 21·c2 = 55. Their determinant is -1, so c1 = c2 = 1. The next term is 55 + 34 = 89, and 89 modulo 64 is 25.

## Why It Works

1. The sequence obeys an order-K recurrence, so the 2K given terms fix the next term once any fitting rule is known.
2. Two rules that both fit the 2K terms differ by a vector whose generated sequence is zero on K consecutive positions. That sequence obeys the same recurrence, so it stays zero and the two rules predict the same next term.
3. Modulo a prime p, each nonzero value is invertible, so Berlekamp-Massey returns the shortest fitting rule and the prediction in O(K^2).
4. Modulo p^e, a pivot with valuation d equals p^d times a unit. The unit is invertible modulo p^e, so the row and the column can still be cleared.
5. Picking the entry with the smallest valuation makes each entry in its row and column divisible by p^d, so each division by p^d is exact.
6. A column that is all zeros becomes a free variable, and the program sets it to zero. The prediction does not depend on that choice.
7. Column swaps and column updates change the variables, so they update `predictionVector` in step. The final prediction is the dot product of that vector with the solved variables.
8. The prime powers of M are coprime, so the Chinese remainder theorem rebuilds the answer modulo M.

| name | meaning |
|---|---|
| `ReadInteger` | skips separators and reads one decimal value |
| `MultiplyModulo` | multiplies two residues with a precomputed reciprocal |
| `InverseModulo` | extended Euclid inverse for coprime values |
| `Factorize` | trial division into prime powers |
| `BerlekampMassey` | shortest recurrence modulo a prime |
| `SolvePrimePrediction` | next term modulo a prime |
| `SolvePrimePowerPrediction` | next term modulo a prime power |
| `skeletonMatrix` | the K equations of one prime power |
| `predictionVector` | maps a solved variable to the final term |
| `bestValuation` | smallest count of factors p in the remaining block |
| `bestPower` | p raised to `bestValuation` |
| `combinedModulus` | running product inside the Chinese remainder step |

## Code

**Input and output.** The reader loads the whole input once and never calls a per-line reader. The scanner skips any separator, so spaces, tabs, CRLF and blank lines need no special case. Answers go through a fixed byte buffer.

```cpp
void LoadInput() {
  std::size_t total = 0;
  while (total < static_cast<std::size_t>(inputCapacity)) {
    std::size_t chunk = std::fread(inputStorage + total, 1,
                                   static_cast<std::size_t>(inputCapacity) - total, stdin);
    if (chunk == 0) break;
    total += chunk;
  }
  inputLength = static_cast<int>(total);
  inputCursor = 0;
}

long long ReadInteger() {
  while (inputCursor < inputLength) {
    unsigned char symbol = inputStorage[inputCursor];
    if ((symbol >= '0' && symbol <= '9') || symbol == '-') break;
    ++inputCursor;
  }
  bool negative = false;
  if (inputCursor < inputLength && inputStorage[inputCursor] == '-') {
    negative = true;
    ++inputCursor;
  }
  long long value = 0;
  while (inputCursor < inputLength) {
    unsigned char symbol = inputStorage[inputCursor];
    if (symbol < '0' || symbol > '9') break;
    value = value * 10 + static_cast<long long>(symbol - '0');
    ++inputCursor;
  }
  return negative ? -value : value;
}
```

**Field arithmetic.** A `Field` carries the modulus and a reciprocal. `MultiplyModulo` uses one 64-bit product and one multiply-shift, so the hot loops avoid hardware division. The conditional subtraction keeps the result below the modulus.

```cpp
Field MakeField(std::uint32_t modulus) {
  Field field;
  field.modulus = modulus;
  field.powerOfTwo = (modulus & (modulus - 1)) == 0;
  field.mask = modulus - 1;
  field.reciprocal = static_cast<std::uint64_t>(
      (static_cast<unsigned __int128>(1) << 64) / modulus);
  return field;
}

__attribute__((always_inline)) inline std::uint32_t AddModulo(std::uint32_t left, std::uint32_t right, std::uint32_t modulus) {
  std::uint32_t sum = left + right;
  return sum >= modulus ? sum - modulus : sum;
}

__attribute__((always_inline)) inline std::uint32_t SubtractModulo(std::uint32_t left, std::uint32_t right,
                                    std::uint32_t modulus) {
  return left >= right ? left - right : left + modulus - right;
}

__attribute__((always_inline)) inline std::uint32_t MultiplyModulo(const Field &field, std::uint32_t left,
                                    std::uint32_t right) {
  std::uint64_t product = static_cast<std::uint64_t>(left) * right;
  std::uint64_t quotient = static_cast<std::uint64_t>(
      (static_cast<unsigned __int128>(product) * field.reciprocal) >> 64);
  std::uint32_t remainder = static_cast<std::uint32_t>(product - quotient * field.modulus);
  return remainder >= field.modulus ? remainder - field.modulus : remainder;
}

__attribute__((always_inline)) inline std::uint32_t RemainderModulo(const Field &field, std::uint32_t value) {
  std::uint64_t quotient = static_cast<std::uint64_t>(
      (static_cast<unsigned __int128>(value) * field.reciprocal) >> 64);
  std::uint32_t remainder = static_cast<std::uint32_t>(value - quotient * field.modulus);
  if (remainder >= field.modulus) remainder -= field.modulus;
  return remainder;
}
```

**Inverse and factorization.** `InverseModulo` runs the extended Euclidean algorithm. `BuildFactorPrimes` fills a list of primes up to 46341 once, and `Factorize` splits a modulus into prime powers.

```cpp
std::uint32_t InverseModulo(std::uint32_t value, std::uint32_t modulus) {
  std::int64_t previousCoefficient = 1;
  std::int64_t coefficient = 0;
  std::int64_t previousRemainder = value;
  std::int64_t remainder = modulus;
  while (remainder != 0) {
    std::int64_t quotient = previousRemainder / remainder;
    std::int64_t temporary = previousRemainder - quotient * remainder;
    previousRemainder = remainder;
    remainder = temporary;
    temporary = previousCoefficient - quotient * coefficient;
    previousCoefficient = coefficient;
    coefficient = temporary;
  }
  previousCoefficient %= static_cast<std::int64_t>(modulus);
  if (previousCoefficient < 0) previousCoefficient += modulus;
  return static_cast<std::uint32_t>(previousCoefficient);
}

void BuildFactorPrimes() {
  static bool composite[sieveLimit + 1];
  for (int value = 2; value <= sieveLimit; ++value) {
    if (composite[value]) continue;
    factorPrimes[factorPrimeCount++] = static_cast<std::uint32_t>(value);
    for (long long multiple = static_cast<long long>(value) * value;
         multiple <= sieveLimit; multiple += value)
      composite[multiple] = true;
  }
}

int Factorize(std::uint32_t modulus, std::uint32_t *primes, int *exponents,
              std::uint32_t *powers) {
  int count = 0;
  std::uint32_t remaining = modulus;
  for (int index = 0; index < factorPrimeCount; ++index) {
    std::uint32_t candidate = factorPrimes[index];
    if (static_cast<std::uint64_t>(candidate) * candidate > remaining) break;
    if (remaining % candidate != 0) continue;
    int exponent = 0;
    std::uint32_t power = 1;
    while (remaining % candidate == 0) {
      remaining /= candidate;
      ++exponent;
      power *= candidate;
    }
    primes[count] = candidate;
    exponents[count] = exponent;
    powers[count] = power;
    ++count;
  }
  if (remaining > 1) {
    primes[count] = remaining;
    exponents[count] = 1;
    powers[count] = remaining;
    ++count;
  }
  return count;
}
```

**Prime solve.** `BerlekampMassey` keeps a connection polynomial and a discrepancy. A zero discrepancy advances the shift; a nonzero one updates the polynomial and records the length of the shortest rule.

```cpp
int BerlekampMassey(const std::uint32_t *terms, int order, const Field &field,
                    std::uint32_t *connection) {
  int termCount = 2 * order;
  std::uint32_t sequence[maximumTermCount];
  std::uint32_t previous[maximumTermCount + 2];
  std::uint32_t saved[maximumTermCount + 2];
  for (int i = 0; i < termCount; ++i) sequence[i] = RemainderModulo(field, terms[i]);
  for (int i = 0; i <= termCount; ++i) {
    connection[i] = 0;
    previous[i] = 0;
  }
  connection[0] = 1;
  previous[0] = 1;
  int length = 0;
  int shift = 1;
  std::uint32_t lastDiscrepancy = 1;
  for (int position = 0; position < termCount; ++position) {
    unsigned __int128 accumulator = 0;
    for (int i = 1; i <= length; ++i)
      accumulator += static_cast<unsigned __int128>(connection[i]) * sequence[position - i];
    std::uint32_t discrepancy = sequence[position];
    if (length > 0)
      discrepancy = AddModulo(discrepancy,
                              static_cast<std::uint32_t>(accumulator % field.modulus),
                              field.modulus);
    if (discrepancy == 0) {
      ++shift;
      continue;
    }
    std::uint32_t scale = MultiplyModulo(
        field, discrepancy, InverseModulo(lastDiscrepancy, field.modulus));
    for (int i = 0; i <= termCount; ++i) saved[i] = connection[i];
    int limit = termCount - shift;
    for (int i = 0; i <= limit; ++i)
      connection[i + shift] = SubtractModulo(
          connection[i + shift], MultiplyModulo(field, scale, previous[i]), field.modulus);
    if (2 * length <= position) {
      length = position + 1 - length;
      for (int i = 0; i <= termCount; ++i) previous[i] = saved[i];
      lastDiscrepancy = discrepancy;
      shift = 1;
    } else {
      ++shift;
    }
  }
  return length;
}
```

`SolvePrimePrediction` applies the shortest rule once to the last terms of the case.

```cpp
std::uint32_t SolvePrimePrediction(const std::uint32_t *terms, int order,
                                   std::uint32_t prime) {
  Field field = MakeField(prime);
  std::uint32_t connection[maximumTermCount + 2];
  int length = BerlekampMassey(terms, order, field, connection);
  std::uint32_t prediction = 0;
  for (int i = 1; i <= length; ++i) {
    std::uint32_t coefficient = connection[i] == 0 ? 0 : prime - connection[i];
    prediction = AddModulo(
        prediction,
        MultiplyModulo(field, coefficient, RemainderModulo(field, terms[2 * order - i])),
        prime);
  }
  return prediction;
}
```

**Prime-power solve.** `SolvePrimePowerPrediction` loads the K equations into `skeletonMatrix` and the prediction coefficients into `predictionVector`. The pivot search looks for the entry with the smallest number of factors p, and the factor p is peeled off with a residue table when the modulus is small.

```cpp
std::uint32_t SolvePrimePowerPrediction(const std::uint32_t *terms, int order,
                                       std::uint32_t prime, std::uint32_t primePower) {
  Field field = MakeField(primePower);
  Field primeField = MakeField(prime);
  const std::uint8_t *residue = nullptr;
  if (primePower <= tableLimit) {
    for (std::uint32_t value = 0; value < primePower; ++value)
      residueTable[value] = static_cast<std::uint8_t>(value % prime);
    residue = residueTable;
  }
  for (int row = 0; row < order; ++row) {
    for (int column = 0; column < order; ++column)
      skeletonMatrix[row][column] =
          terms[order + row - 1 - column] % primePower;
    skeletonRightSide[row] = terms[order + row] % primePower;
    predictionVector[row] = terms[2 * order - 1 - row] % primePower;
  }
  for (int step = 0; step < order; ++step) {
    int bestRow = -1;
    int bestColumn = -1;
    int bestValuation = 0x7fffffff;
    std::uint32_t bestPower = 1;
    for (int row = step; row < order; ++row)
      for (int column = step; column < order; ++column) {
        std::uint32_t value = skeletonMatrix[row][column];
        if (value == 0) continue;
        int valuation;
        std::uint32_t power;
        if (prime == 2) {
          valuation = __builtin_ctz(value);
          power = static_cast<std::uint32_t>(1) << valuation;
        } else {
          valuation = 0;
          power = 1;
          std::uint32_t current = value;
          for (;;) {
            std::uint32_t remainder =
                residue != nullptr ? residue[current] : RemainderModulo(primeField, current);
            if (remainder != 0) break;
            current /= prime;
            ++valuation;
            power *= prime;
          }
        }
        if (valuation < bestValuation) {
          bestValuation = valuation;
          bestPower = power;
          bestRow = row;
          bestColumn = column;
          if (valuation == 0) goto pivotFound;
        }
      }
  pivotFound:
    if (bestRow < 0) break;
```

After the elimination the matrix is diagonal. Each diagonal entry p^d·u is inverted modulo p^(e-d), and the solved variable is folded into the prediction.

```cpp
  std::uint32_t prediction = 0;
  for (int step = 0; step < order; ++step) {
    std::uint32_t diagonal = skeletonMatrix[step][step];
    if (diagonal == 0) continue;
    int valuation = 0;
    std::uint32_t power = 1;
    std::uint32_t reduced = diagonal;
    if (prime == 2) {
      valuation = __builtin_ctz(diagonal);
      power = static_cast<std::uint32_t>(1) << valuation;
    } else {
      for (;;) {
        std::uint32_t remainder =
            residue != nullptr ? residue[reduced] : RemainderModulo(primeField, reduced);
        if (remainder != 0) break;
        reduced /= prime;
        ++valuation;
        power *= prime;
      }
    }
    std::uint32_t reducedModulus = primePower / power;
    std::uint32_t digit =
        (skeletonRightSide[step] / power) % reducedModulus;
    std::uint32_t inverse = InverseModulo((diagonal / power) % reducedModulus, reducedModulus);
    std::uint32_t value =
        static_cast<std::uint32_t>(static_cast<std::uint64_t>(digit) * inverse % reducedModulus);
    prediction = AddModulo(
        prediction, MultiplyModulo(field, predictionVector[step], value), primePower);
  }
  return prediction;
}
```

**Case driver and recombination.** A prime factor goes through the Berlekamp-Massey path. A higher prime power goes through `SolvePrimePowerPrediction`. The last loop applies the Chinese remainder theorem with `combinedModulus`.

```cpp
    int factorCount = Factorize(modulus, primes, exponents, powers);
    std::uint32_t answer = 0;
    std::uint64_t combinedModulus = 1;
    for (int index = 0; index < factorCount; ++index) {
      std::uint32_t residue;
      if (exponents[index] == 1) {
        residue = SolvePrimePrediction(terms, order, primes[index]);
      } else {
        residue = SolvePrimePowerPrediction(terms, order, primes[index], powers[index]);
      }
      std::uint32_t power = powers[index];
      std::uint64_t previousModulus = combinedModulus;
      combinedModulus *= power;
      Field powerField = MakeField(power);
      std::uint32_t inverse =
          InverseModulo(static_cast<std::uint32_t>(previousModulus % power), power);
      std::uint32_t difference =
          SubtractModulo(residue, static_cast<std::uint32_t>(answer % power), power);
      std::uint32_t correction = MultiplyModulo(powerField, difference, inverse);
      std::uint64_t total = static_cast<std::uint64_t>(answer) + previousModulus * correction;
      answer = static_cast<std::uint32_t>(total % combinedModulus);
    }
    WriteAnswer(answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | one pass to 46341 | flag array |
| factorization | trial division to the square root of M | two short lists |
| prime solve | O(K^2) per prime factor | O(K) |
| prime-power solve | O(K^3) per prime power | K by K matrix |
| recombination | one inverse per prime power | output buffer |

| measure | Big O |
|---|---|
| per case, prime modulus | O(K^2) |
| per case, prime power | O(K^3) |
| factorization | O(pi(sqrt M)) |
| working space | O(K^2) |
| input handling | O(total bytes) |

A squarefree modulus with nine small primes is the common heavy shape, and all nine parts use the O(K^2) path. A modulus with six prime powers of exponent two is the heaviest shape, and the six parts use the O(K^3) path. At K equal to 50 the matrix holds 2500 cells, so each part stays small.
