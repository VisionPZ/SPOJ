#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>

namespace {

constexpr int maximumOrder = 50;
constexpr int maximumTermCount = 100;
constexpr int maximumFactors = 12;
constexpr int inputCapacity = 1 << 23;
constexpr int outputCapacity = 1 << 16;
constexpr int tableLimit = 256;
constexpr int sieveLimit = 46341;

unsigned char inputStorage[inputCapacity];
int inputLength = 0;
int inputCursor = 0;

char outputStorage[outputCapacity];
int outputLength = 0;

std::uint8_t residueTable[tableLimit];

std::uint32_t factorPrimes[4800];
int factorPrimeCount = 0;

struct Field {
  std::uint32_t modulus;
  std::uint32_t mask;
  std::uint64_t reciprocal;
  bool powerOfTwo;
};

std::uint32_t skeletonMatrix[maximumOrder][maximumOrder];
std::uint32_t skeletonRightSide[maximumOrder];
std::uint32_t predictionVector[maximumOrder];

void FlushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputStorage, 1, static_cast<std::size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void WriteAnswer(std::uint32_t value) {
  if (outputLength + 12 > outputCapacity) FlushOutput();
  char digits[12];
  int count = 0;
  if (value == 0) {
    digits[count++] = '0';
  } else {
    while (value > 0) {
      digits[count++] = static_cast<char>('0' + static_cast<int>(value % 10));
      value /= 10;
    }
  }
  while (count > 0) outputStorage[outputLength++] = digits[--count];
  outputStorage[outputLength++] = '\n';
}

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
    if (bestRow != step) {
      for (int column = 0; column < order; ++column) {
        std::uint32_t saved = skeletonMatrix[step][column];
        skeletonMatrix[step][column] = skeletonMatrix[bestRow][column];
        skeletonMatrix[bestRow][column] = saved;
      }
      std::uint32_t savedRight = skeletonRightSide[step];
      skeletonRightSide[step] = skeletonRightSide[bestRow];
      skeletonRightSide[bestRow] = savedRight;
    }
    if (bestColumn != step) {
      for (int row = 0; row < order; ++row) {
        std::uint32_t saved = skeletonMatrix[row][step];
        skeletonMatrix[row][step] = skeletonMatrix[row][bestColumn];
        skeletonMatrix[row][bestColumn] = saved;
      }
      std::uint32_t savedVector = predictionVector[step];
      predictionVector[step] = predictionVector[bestColumn];
      predictionVector[bestColumn] = savedVector;
    }
    std::uint32_t pivot = skeletonMatrix[step][step];
    std::uint32_t pivotInverse = InverseModulo(pivot / bestPower, primePower);
    for (int row = step + 1; row < order; ++row) {
      std::uint32_t entry = skeletonMatrix[row][step];
      if (entry == 0) continue;
      skeletonMatrix[row][step] = 0;
      std::uint32_t factor =
          MultiplyModulo(field, entry / bestPower, pivotInverse);
      if (factor == 0) continue;
      for (int column = step + 1; column < order; ++column)
        skeletonMatrix[row][column] = SubtractModulo(
            skeletonMatrix[row][column],
            MultiplyModulo(field, factor, skeletonMatrix[step][column]), primePower);
      skeletonRightSide[row] = SubtractModulo(
          skeletonRightSide[row],
          MultiplyModulo(field, factor, skeletonRightSide[step]), primePower);
    }
    for (int column = step + 1; column < order; ++column) {
      std::uint32_t entry = skeletonMatrix[step][column];
      if (entry == 0) continue;
      skeletonMatrix[step][column] = 0;
      std::uint32_t factor = MultiplyModulo(field, entry / bestPower, pivotInverse);
      if (factor == 0) continue;
      predictionVector[column] = SubtractModulo(
          predictionVector[column],
          MultiplyModulo(field, factor, predictionVector[step]), primePower);
    }
  }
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

}

int main() {
  BuildFactorPrimes();
  LoadInput();
  if (inputLength == 0) return 0;
  int caseCount = static_cast<int>(ReadInteger());
  std::uint32_t terms[maximumTermCount];
  std::uint32_t primes[maximumFactors];
  int exponents[maximumFactors];
  std::uint32_t powers[maximumFactors];
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int order = static_cast<int>(ReadInteger());
    std::uint32_t modulus = static_cast<std::uint32_t>(ReadInteger());
    int termCount = 2 * order;
    for (int i = 0; i < termCount; ++i) {
      long long raw = ReadInteger();
      if (modulus > 1) {
        raw %= static_cast<long long>(modulus);
        if (raw < 0) raw += modulus;
      } else {
        raw = 0;
      }
      terms[i] = static_cast<std::uint32_t>(raw);
    }
    if (modulus == 1) {
      WriteAnswer(0);
      continue;
    }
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
  }
  FlushOutput();
  return 0;
}
