#include <cstdint>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

static const char digitSymbols[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
static const uint64_t blockCeiling = uint64_t(1) << 30;
static const size_t flushBlockBytes = 1u << 18;
typedef unsigned __int128 WideValue;

struct BlockSpec {
  uint64_t base;
  uint32_t width;
};

struct FastDivisor {
  uint64_t divisor;
  uint64_t magic;
  uint32_t shift;
  bool powerOfTwo;
};

static BlockSpec chooseBlock(uint32_t radix) {
  uint64_t value = 1;
  uint32_t width = 0;
  while (value * radix <= blockCeiling) {
    value *= radix;
    width += 1;
  }
  BlockSpec result;
  result.base = value;
  result.width = width;
  return result;
}

static FastDivisor makeDivisor(uint64_t divisor) {
  FastDivisor result;
  result.divisor = divisor;
  result.powerOfTwo = (divisor & (divisor - 1)) == 0;
  if (result.powerOfTwo) {
    result.shift = 0;
    uint64_t probe = divisor;
    while (probe > 1) {
      result.shift += 1;
      probe >>= 1;
    }
    result.magic = 0;
  } else {
    result.shift = 0;
    result.magic = UINT64_MAX / divisor + 1;
  }
  return result;
}

static uint64_t divideWithRemainder(uint64_t value, const FastDivisor& helper,
                                    uint64_t& remainder) {
  uint64_t quotient = 0;
  if (helper.powerOfTwo) {
    quotient = value >> helper.shift;
    remainder = value & (helper.divisor - 1);
    return quotient;
  }
  quotient = static_cast<uint64_t>((WideValue(value) * helper.magic) >> 64);
  uint64_t product = quotient * helper.divisor;
  if (product > value) {
    quotient -= 1;
    product -= helper.divisor;
  }
  remainder = value - product;
  if (remainder >= helper.divisor) {
    quotient += 1;
    remainder -= helper.divisor;
  }
  return quotient;
}

static int symbolValue(char symbol) {
  if (symbol >= '0' && symbol <= '9') return symbol - '0';
  return symbol - 'A' + 10;
}

static uint64_t divideSmall(vector<uint64_t>& limbs, const FastDivisor& divisor,
                            uint64_t base) {
  uint64_t remainder = 0;
  uint64_t partition = 0;
  for (size_t index = limbs.size(); index > 0; --index) {
    uint64_t current = remainder * base + limbs[index - 1];
    limbs[index - 1] = divideWithRemainder(current, divisor, partition);
    remainder = partition;
  }
  return remainder;
}

static void multiplySmall(vector<uint64_t>& limbs, uint64_t factor,
                          const FastDivisor& divisor) {
  uint64_t carry = 0;
  uint64_t partition = 0;
  for (size_t index = 0; index < limbs.size(); ++index) {
    uint64_t current = limbs[index] * factor + carry;
    carry = divideWithRemainder(current, divisor, partition);
    limbs[index] = partition;
  }
}

static bool isZero(const vector<uint64_t>& limbs) {
  for (size_t index = 0; index < limbs.size(); ++index) {
    if (limbs[index] != 0) return false;
  }
  return true;
}

static string convertInteger(const string& integerPart, uint32_t sourceRadix,
                             uint32_t targetRadix, const BlockSpec& sourceBlock,
                             const BlockSpec& targetBlock) {
  FastDivisor sourceDivisor = makeDivisor(sourceBlock.base);
  FastDivisor targetDivisor = makeDivisor(targetBlock.base);
  vector<uint64_t> limbs(1, 0);
  uint64_t partition = 0;
  for (size_t index = 0; index < integerPart.size(); ++index) {
    uint64_t digit = static_cast<uint64_t>(symbolValue(integerPart[index]));
    uint64_t carry = digit;
    for (size_t limbIndex = 0; limbIndex < limbs.size(); ++limbIndex) {
      uint64_t current = limbs[limbIndex] * sourceRadix + carry;
      carry = divideWithRemainder(current, sourceDivisor, partition);
      limbs[limbIndex] = partition;
    }
    while (carry > 0) {
      limbs.push_back(carry);
      carry = 0;
    }
  }
  while (limbs.size() > 1 && limbs.back() == 0) limbs.pop_back();

  vector<uint64_t> chunks;
  if (!isZero(limbs)) {
    vector<uint64_t> work = limbs;
    while (!isZero(work)) {
      chunks.push_back(divideSmall(work, targetDivisor, sourceBlock.base));
    }
  }

  string result;
  if (chunks.empty()) {
    result.push_back('0');
    return result;
  }
  int digits[64];
  size_t highest = chunks.size() - 1;
  uint64_t value = chunks[highest];
  for (uint32_t position = 0; position < targetBlock.width; ++position) {
    digits[position] = static_cast<int>(value % targetRadix);
    value /= targetRadix;
  }
  int start = static_cast<int>(targetBlock.width) - 1;
  while (start > 0 && digits[start] == 0) --start;
  for (int position = start; position >= 0; --position) {
    result.push_back(digitSymbols[digits[position]]);
  }
  for (size_t chunkIndex = highest; chunkIndex > 0; --chunkIndex) {
    value = chunks[chunkIndex - 1];
    for (uint32_t position = 0; position < targetBlock.width; ++position) {
      digits[position] = static_cast<int>(value % targetRadix);
      value /= targetRadix;
    }
    for (int position = static_cast<int>(targetBlock.width) - 1; position >= 0; --position) {
      result.push_back(digitSymbols[digits[position]]);
    }
  }
  return result;
}

static string convertFraction(const string& fractionPart, uint32_t sourceRadix,
                              uint32_t targetRadix, int targetDigits,
                              const BlockSpec& sourceBlock,
                              const BlockSpec& targetBlock) {
  FastDivisor sourceDivisor = makeDivisor(sourceBlock.base);
  int count = static_cast<int>(fractionPart.size());
  int limbCount = (count + static_cast<int>(sourceBlock.width) - 1) /
                  static_cast<int>(sourceBlock.width);
  vector<uint64_t> numerator(static_cast<size_t>(limbCount) + 2, 0);
  for (int index = 0; index < count; ++index) {
    int digit = symbolValue(fractionPart[index]);
    int limbIndex = limbCount - 1 - index / static_cast<int>(sourceBlock.width);
    int shift = static_cast<int>(sourceBlock.width) - 1 -
                index % static_cast<int>(sourceBlock.width);
    uint64_t place = 1;
    for (int step = 0; step < shift; ++step) place *= sourceRadix;
    numerator[static_cast<size_t>(limbIndex)] += static_cast<uint64_t>(digit) * place;
  }

  string result;
  result.reserve(static_cast<size_t>(targetDigits));
  int digits[64];
  while (static_cast<int>(result.size()) < targetDigits) {
    multiplySmall(numerator, targetBlock.base, sourceDivisor);
    uint64_t chunk = numerator[static_cast<size_t>(limbCount)];
    if (static_cast<size_t>(limbCount) + 1 < numerator.size()) {
      chunk += numerator[static_cast<size_t>(limbCount) + 1] * sourceBlock.base;
      numerator[static_cast<size_t>(limbCount) + 1] = 0;
    }
    numerator[static_cast<size_t>(limbCount)] = 0;
    uint64_t value = chunk;
    for (uint32_t position = 0; position < targetBlock.width; ++position) {
      digits[position] = static_cast<int>(value % targetRadix);
      value /= targetRadix;
    }
    int wanted = targetDigits - static_cast<int>(result.size());
    if (wanted > static_cast<int>(targetBlock.width)) wanted = static_cast<int>(targetBlock.width);
    for (int position = static_cast<int>(targetBlock.width) - 1;
         position >= static_cast<int>(targetBlock.width) - wanted; --position) {
      result.push_back(digitSymbols[digits[position]]);
    }
  }
  return result;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);

  string outputBuffer;
  int caseCount = 0;
  cin >> caseCount;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    string numberText;
    uint32_t sourceRadix = 0;
    uint32_t targetRadix = 0;
    int targetDigits = 0;
    cin >> numberText >> sourceRadix >> targetRadix >> targetDigits;
    size_t comma = numberText.find(',');
    string integerPart;
    string fractionPart;
    if (comma == string::npos) {
      integerPart = numberText;
    } else {
      integerPart = numberText.substr(0, comma);
      fractionPart = numberText.substr(comma + 1);
    }
    BlockSpec sourceBlock = chooseBlock(sourceRadix);
    BlockSpec targetBlock = chooseBlock(targetRadix);
    string integerDigits = convertInteger(integerPart, sourceRadix, targetRadix,
                                           sourceBlock, targetBlock);
    string fractionDigits = convertFraction(fractionPart, sourceRadix, targetRadix,
                                             targetDigits, sourceBlock, targetBlock);
    outputBuffer += integerDigits;
    outputBuffer.push_back(',');
    outputBuffer += fractionDigits;
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= flushBlockBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}
