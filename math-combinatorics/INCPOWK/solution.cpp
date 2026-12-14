#include <cstdint>
#include <cstdio>

namespace {
constexpr int kMaxLimbs = 128;
constexpr uint32_t kLimbBase = 1000000000u;
constexpr int kChunkBits = 9;

struct Big {
  uint32_t limb[kMaxLimbs];
  int size;
};

void setZero(Big& value) {
  value.size = 1;
  value.limb[0] = 0;
}

void fromDecimal(Big& value, const char* text) {
  setZero(value);
  for (const char* p = text; *p != '\0'; ++p) {
    uint64_t carry = static_cast<uint64_t>(*p - '0');
    for (int i = 0; i < value.size; ++i) {
      uint64_t current = static_cast<uint64_t>(value.limb[i]) * 10 + carry;
      value.limb[i] = static_cast<uint32_t>(current % kLimbBase);
      carry = current / kLimbBase;
    }
    while (carry != 0) {
      value.limb[value.size] = static_cast<uint32_t>(carry % kLimbBase);
      ++value.size;
      carry /= kLimbBase;
    }
  }
}

bool isZero(const Big& value) {
  return value.size == 1 && value.limb[0] == 0;
}

uint32_t divideSmall(Big& value, uint32_t divisor) {
  uint64_t remainder = 0;
  for (int i = value.size - 1; i >= 0; --i) {
    uint64_t current = remainder * kLimbBase + value.limb[i];
    value.limb[i] = static_cast<uint32_t>(current / divisor);
    remainder = current % divisor;
  }
  while (value.size > 1 && value.limb[value.size - 1] == 0) --value.size;
  return static_cast<uint32_t>(remainder);
}

void multiplyAddSmall(Big& value, uint32_t factor, uint32_t addend) {
  uint64_t carry = addend;
  for (int i = 0; i < value.size; ++i) {
    uint64_t current = static_cast<uint64_t>(value.limb[i]) * factor + carry;
    value.limb[i] = static_cast<uint32_t>(current % kLimbBase);
    carry = current / kLimbBase;
  }
  while (carry != 0) {
    value.limb[value.size] = static_cast<uint32_t>(carry % kLimbBase);
    ++value.size;
    carry /= kLimbBase;
  }
}

void print(const Big& value) {
  std::printf("%u", static_cast<unsigned>(value.limb[value.size - 1]));
  for (int i = value.size - 2; i >= 0; --i) {
    std::printf("%09u", static_cast<unsigned>(value.limb[i]));
  }
  std::printf("\n");
}
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char digits[512];
  while (caseCount-- > 0) {
    int base;
    if (std::scanf("%d %511s", &base, digits) != 2) return 0;
    Big n;
    fromDecimal(n, digits);
    uint32_t chunks[128];
    int lengths[128];
    int chunkCount = 0;
    while (!isZero(n)) {
      uint32_t remainder = divideSmall(n, 1u << kChunkBits);
      int length = kChunkBits;
      if (isZero(n)) {
        while (length > 1 && (remainder >> (length - 1)) == 0) --length;
      }
      chunks[chunkCount] = remainder;
      lengths[chunkCount] = length;
      ++chunkCount;
    }
    Big value;
    setZero(value);
    for (int i = chunkCount - 1; i >= 0; --i) {
      uint32_t addend = 0;
      uint32_t place = 1;
      for (int j = 0; j < lengths[i]; ++j) {
        if (((chunks[i] >> j) & 1u) != 0) addend += place;
        place *= static_cast<uint32_t>(base);
      }
      multiplyAddSmall(value, place, addend);
    }
    print(value);
  }
  return 0;
}
