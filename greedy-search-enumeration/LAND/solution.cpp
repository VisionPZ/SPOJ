#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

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

}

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
