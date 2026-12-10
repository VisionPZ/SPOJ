#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>

typedef uint8_t u8;
typedef uint32_t u32;
typedef uint64_t u64;
typedef int64_t i64;

static const u32 wheelResidue[8] = {1, 7, 11, 13, 17, 19, 23, 29};
static const u32 wheelGap[8] = {6, 4, 2, 4, 2, 4, 6, 2};
static const int wheelRank[30] = {
  -1, 0, -1, -1, -1, -1, -1, 1, -1, -1,
  -1, 2, -1, 3, -1, -1, -1, 4, -1, 5,
  -1, -1, -1, 6, -1, -1, -1, -1, -1, 7
};

static char* inputData = nullptr;
static size_t inputLength = 0;
static size_t inputCapacity = 0;
static size_t scanPos = 0;

static char outputBuffer[1 << 16];
static size_t outputLength = 0;

static std::vector<u32> primeValues;

static inline u64 multiplyMod(u64 leftValue, u64 rightValue, u64 modulusValue) {
  i64 quotient = (i64)((long double)leftValue * (long double)rightValue / (long double)modulusValue);
  i64 remainder = (i64)((unsigned __int128)leftValue * rightValue - (unsigned __int128)quotient * modulusValue);
  if (remainder < 0) remainder += (i64)modulusValue;
  if ((u64)remainder >= modulusValue) remainder -= (i64)modulusValue;
  return (u64)remainder;
}

static inline u64 powerMod(u64 baseValue, u64 exponentValue, u64 modulusValue) {
  u64 powerResult = 1 % modulusValue;
  u64 currentBase = baseValue % modulusValue;
  while (exponentValue > 0) {
    if (exponentValue & 1) powerResult = multiplyMod(powerResult, currentBase, modulusValue);
    exponentValue >>= 1;
    if (exponentValue) currentBase = multiplyMod(currentBase, currentBase, modulusValue);
  }
  return powerResult;
}

static inline u64 legendreExponent(u64 argument, u64 primeValue) {
  u64 total = 0;
  while (argument >= primeValue) {
    argument /= primeValue;
    total += argument;
  }
  return total;
}

static inline i64 stripFactor(u64& value, u64 primeValue) {
  i64 total = 0;
  while (value % primeValue == 0) {
    value /= primeValue;
    total++;
  }
  return total;
}

static int firstPrimeAbove(u64 bound) {
  int low = 0;
  int high = (int)primeValues.size();
  while (low < high) {
    int middle = (low + high) >> 1;
    if ((u64)primeValues[middle] <= bound) low = middle + 1;
    else high = middle;
  }
  return low;
}

static int firstPrimeAboveSquare(u64 argument) {
  int low = 0;
  int high = (int)primeValues.size();
  while (low < high) {
    int middle = (low + high) >> 1;
    u64 primeValue = (u64)primeValues[middle];
    if (primeValue * primeValue <= argument) low = middle + 1;
    else high = middle;
  }
  return low;
}

static void buildPrimes(u32 limit) {
  primeValues.reserve((size_t)(limit / 17) + 16);
  if (limit < 2) return;
  primeValues.push_back(2);
  if (limit >= 3) primeValues.push_back(3);
  if (limit >= 5) primeValues.push_back(5);
  if (limit < 7) return;
  u64 slotCount = (u64)(limit / 30 + 1) * 8;
  std::vector<u8> composite((size_t)(slotCount >> 3) + 1, 0);
  u32 step[8];
  for (u64 slot = 1; slot < slotCount; slot++) {
    if (composite[slot >> 3] & (u8)(1u << (slot & 7))) continue;
    u32 candidate = (u32)(slot >> 3) * 30 + wheelResidue[slot & 7];
    if (candidate > limit) break;
    primeValues.push_back(candidate);
    if ((u64)candidate * candidate > limit) continue;
    u32 residueClass = candidate % 30;
    for (int index = 0; index < 8; index++) {
      u32 fromResidue = (residueClass * wheelResidue[index]) % 30;
      u64 total = (u64)fromResidue + (u64)candidate * wheelGap[index];
      step[index] = (u32)((total / 30) * 8 + (u32)wheelRank[total % 30] - (u32)wheelRank[fromResidue]);
    }
    u64 square = (u64)candidate * candidate;
    u64 markSlot = (square / 30) * 8 + (u64)wheelRank[square % 30];
    int gapClass = wheelRank[residueClass];
    while (markSlot < slotCount) {
      composite[markSlot >> 3] |= (u8)(1u << (markSlot & 7));
      markSlot += step[gapClass];
      gapClass = (gapClass + 1) & 7;
    }
  }
}

static u64 answerFor(u32 polygonSize, u32 pieceCount, u64 modulusValue) {
  if (pieceCount == 1) return 1 % modulusValue;
  if (pieceCount == 2) return ((u64)polygonSize * (u64)(polygonSize - 3) / 2) % modulusValue;
  u64 argument = (u64)polygonSize + pieceCount - 2;
  u64 leftArgument = pieceCount - 1;
  u64 rightArgument = (u64)polygonSize - pieceCount - 2;
  u32 smallBound = (u32)std::max<u64>(leftArgument, rightArgument);
  int fastStart = firstPrimeAbove(smallBound);
  int squareStart = firstPrimeAboveSquare(argument);
  if (squareStart > fastStart) fastStart = squareStart;
  int endIndex = firstPrimeAbove(argument);
  u64 answer = 1 % modulusValue;
  u64 pieceRemainder = pieceCount;
  u64 firstRemainder = (u64)polygonSize - 1;
  u64 secondRemainder = (u64)polygonSize - 2;
  int primeIndex = 0;
  for (; primeIndex < fastStart && primeIndex < endIndex; primeIndex++) {
    u64 primeValue = primeValues[primeIndex];
    i64 exponent = (i64)legendreExponent(argument, primeValue)
                 - 2 * (i64)legendreExponent(leftArgument, primeValue)
                 - (i64)legendreExponent(rightArgument, primeValue);
    exponent -= stripFactor(pieceRemainder, primeValue);
    exponent -= stripFactor(firstRemainder, primeValue);
    exponent -= stripFactor(secondRemainder, primeValue);
    if (exponent == 1) answer = multiplyMod(answer, primeValue, modulusValue);
    else if (exponent > 1) answer = multiplyMod(answer, powerMod(primeValue, (u64)exponent, modulusValue), modulusValue);
  }
  u64 exceptionPrime[3];
  int exceptionCount[3] = {0, 0, 0};
  int exceptionTotal = 0;
  u64 remainders[3] = {pieceRemainder, firstRemainder, secondRemainder};
  for (int index = 0; index < 3; index++) {
    u64 value = remainders[index];
    if (value <= 1) continue;
    int found = -1;
    for (int slot = 0; slot < exceptionTotal; slot++) if (exceptionPrime[slot] == value) found = slot;
    if (found >= 0) exceptionCount[found]++;
    else {
      exceptionPrime[exceptionTotal] = value;
      exceptionCount[exceptionTotal] = 1;
      exceptionTotal++;
    }
  }
  int boundThree = firstPrimeAbove(argument / 3);
  int boundTwo = firstPrimeAbove(argument / 2);
  int threeHigh = std::min(std::max(boundThree, fastStart), endIndex);
  int twoHigh = std::min(std::max(boundTwo, threeHigh), endIndex);
  int sliceLow[3] = {fastStart, threeHigh, twoHigh};
  int sliceHigh[3] = {threeHigh, twoHigh, endIndex};
  u32 slicePower[3] = {3, 2, 1};
  for (int slice = 0; slice < 3; slice++) {
    int low = sliceLow[slice];
    int high = sliceHigh[slice];
    if (low >= high) continue;
    u64 product = 1 % modulusValue;
    for (int index = low; index < high; index++) {
      u32 candidate = primeValues[index];
      bool excluded = false;
      for (int slot = 0; slot < exceptionTotal; slot++) if (exceptionPrime[slot] == candidate) { excluded = true; break; }
      if (!excluded) product = multiplyMod(product, candidate, modulusValue);
    }
    answer = multiplyMod(answer, powerMod(product, slicePower[slice], modulusValue), modulusValue);
    u64 lowPrime = primeValues[low];
    u64 highPrime = primeValues[high - 1];
    for (int slot = 0; slot < exceptionTotal; slot++) {
      u64 value = exceptionPrime[slot];
      if (value < lowPrime || value > highPrime) continue;
      i64 adjusted = (i64)slicePower[slice] - exceptionCount[slot];
      if (adjusted > 0) answer = multiplyMod(answer, powerMod(value, (u64)adjusted, modulusValue), modulusValue);
    }
  }
  return answer;
}

static void appendNumber(u64 value) {
  char digits[24];
  int count = 0;
  do {
    digits[count++] = (char)('0' + (value % 10));
    value /= 10;
  } while (value > 0);
  if (outputLength + (size_t)count + 1 > sizeof(outputBuffer)) {
    fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
  while (count > 0) outputBuffer[outputLength++] = digits[--count];
  outputBuffer[outputLength++] = '\n';
}

int main() {
  inputCapacity = 1 << 20;
  inputData = (char*)malloc(inputCapacity);
  for (;;) {
    if (inputLength + (1 << 20) > inputCapacity) {
      inputCapacity *= 2;
      inputData = (char*)realloc(inputData, inputCapacity);
    }
    size_t received = fread(inputData + inputLength, 1, inputCapacity - inputLength, stdin);
    inputLength += received;
    if (received == 0) break;
  }
  std::vector<u32> polygonSizes;
  std::vector<u32> pieceCounts;
  std::vector<u64> moduli;
  u32 largestArgument = 0;
  while (scanPos < inputLength) {
    while (scanPos < inputLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) scanPos++;
    if (scanPos >= inputLength) break;
    u64 values[3] = {0, 0, 0};
    for (int field = 0; field < 3; field++) {
      u64 value = 0;
      while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (u64)(inputData[scanPos] - '0');
        scanPos++;
      }
      values[field] = value;
      while (scanPos < inputLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) scanPos++;
    }
    if (values[0] == 0 && values[1] == 0 && values[2] == 0) break;
    polygonSizes.push_back((u32)values[0]);
    pieceCounts.push_back((u32)values[1]);
    moduli.push_back(values[2]);
    if (values[1] >= 3) {
      u32 argument = (u32)(values[0] + values[1] - 2);
      if (argument > largestArgument) largestArgument = argument;
    }
  }
  if (largestArgument >= 2) buildPrimes(largestArgument);
  for (size_t caseIndex = 0; caseIndex < polygonSizes.size(); caseIndex++) {
    appendNumber(answerFor(polygonSizes[caseIndex], pieceCounts[caseIndex], moduli[caseIndex]));
  }
  fwrite(outputBuffer, 1, outputLength, stdout);
  outputLength = 0;
  return 0;
}
