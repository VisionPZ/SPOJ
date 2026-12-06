#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

using Unsigned128 = unsigned __int128;

static constexpr uint64_t sieveLimit = 100000ULL;
static constexpr size_t flushBlockBytes = 1U << 17;

struct FloorSums {
  Unsigned128 sumZero;
  Unsigned128 sumOne;
  Unsigned128 sumTwo;
};

struct StepVector {
  uint64_t dx;
  uint64_t dy;
};

static StepVector hullStack[65536];

static inline Unsigned128 triangularSum(uint64_t limitVal) {
  if ((limitVal & 1ULL) == 0ULL) {
    return static_cast<Unsigned128>(limitVal >> 1) * (limitVal + 1ULL);
  }
  return static_cast<Unsigned128>(limitVal) * ((limitVal + 1ULL) >> 1);
}

static inline uint64_t integerSqrt(uint64_t value) {
  uint64_t root = static_cast<uint64_t>(std::sqrt(static_cast<long double>(value)));
  while (static_cast<Unsigned128>(root + 1ULL) * (root + 1ULL) <= value) {
    root += 1ULL;
  }
  while (static_cast<Unsigned128>(root) * root > value) {
    root -= 1ULL;
  }
  return root;
}

static inline uint64_t integerCbrt(uint64_t value) {
  uint64_t root = static_cast<uint64_t>(std::cbrt(static_cast<long double>(value)));
  while (static_cast<Unsigned128>(root + 1ULL) * (root + 1ULL) * (root + 1ULL) <= value) {
    root += 1ULL;
  }
  while (static_cast<Unsigned128>(root) * root * root > value) {
    root -= 1ULL;
  }
  return root;
}

static inline bool aboveHyperbola(uint64_t xCoord, uint64_t yCoord, uint64_t targetN) {
  return static_cast<Unsigned128>(xCoord) * yCoord > targetN;
}

static FloorSums floorSumTriple(uint64_t countVal, uint64_t slopeVal, uint64_t offsetVal, uint64_t denomVal) {
  if (countVal == 0ULL) {
    return {0, 0, 0};
  }
  if (countVal == 1ULL) {
    uint64_t quot0 = offsetVal / denomVal;
    return {quot0, 0, static_cast<Unsigned128>(quot0) * quot0};
  }
  if (countVal == 2ULL) {
    uint64_t quot0 = offsetVal / denomVal;
    uint64_t quot1 = (slopeVal + offsetVal) / denomVal;
    return {static_cast<Unsigned128>(quot0) + quot1, quot1,
            static_cast<Unsigned128>(quot0) * quot0 + static_cast<Unsigned128>(quot1) * quot1};
  }
  uint64_t quotA = slopeVal / denomVal;
  uint64_t remA = slopeVal % denomVal;
  uint64_t quotB = offsetVal / denomVal;
  uint64_t remB = offsetVal % denomVal;
  uint64_t linSum64 = (countVal * (countVal - 1ULL)) >> 1;
  Unsigned128 linSum = linSum64;
  uint64_t doubleMinusOne = 2ULL * countVal - 1ULL;
  Unsigned128 sqSum = (linSum64 % 3ULL == 0ULL) ? static_cast<Unsigned128>(linSum64 / 3ULL) * doubleMinusOne
                                               : static_cast<Unsigned128>(linSum64) * (doubleMinusOne / 3ULL);
  Unsigned128 partZero = 0;
  Unsigned128 partOne = 0;
  Unsigned128 partTwo = 0;
  if (remA != 0ULL) {
    Unsigned128 numer = static_cast<Unsigned128>(remA) * (countVal - 1ULL) + remB;
    uint64_t nextCount = (numer >> 64) == 0 ? static_cast<uint64_t>(numer) / denomVal
                                            : static_cast<uint64_t>(numer / denomVal);
    if (nextCount > 0ULL) {
      FloorSums sub = floorSumTriple(nextCount, denomVal, denomVal - remB - 1ULL, remA);
      Unsigned128 prodMN = static_cast<Unsigned128>(nextCount) * (countVal - 1ULL);
      partZero = prodMN - sub.sumZero;
      partTwo = prodMN * nextCount - (sub.sumOne << 1) - sub.sumZero;
      partOne = linSum * nextCount - ((sub.sumTwo + sub.sumZero) >> 1);
    }
  }
  Unsigned128 resZero = static_cast<Unsigned128>(quotA) * linSum64 + static_cast<Unsigned128>(quotB) * countVal + partZero;
  Unsigned128 resOne = sqSum * quotA + static_cast<Unsigned128>(quotB) * linSum64 + partOne;
  Unsigned128 resTwo = sqSum * (static_cast<Unsigned128>(quotA) * quotA) +
                       static_cast<Unsigned128>(quotB) * quotB * countVal +
                       ((static_cast<Unsigned128>(quotA) * quotB * linSum64) << 1) +
                       ((partOne * quotA + partZero * quotB) << 1) + partTwo;
  return {resZero, resOne, resTwo};
}

static Unsigned128 solveLarge(uint64_t bigN) {
  uint64_t rootN = integerSqrt(bigN);
  uint64_t splitV = integerCbrt(bigN) * 4ULL;
  if (splitV < 1ULL) {
    splitV = 1ULL;
  }
  if (splitV > rootN) {
    splitV = rootN;
  }

  Unsigned128 totalSum = 0;
  for (uint64_t curIdx = 1ULL; curIdx <= splitV; ++curIdx) {
    uint64_t quotVal = bigN / curIdx;
    totalSum += static_cast<Unsigned128>(curIdx) * quotVal + triangularSum(quotVal);
  }
  Unsigned128 triV = triangularSum(splitV);
  totalSum -= triV * splitV;
  totalSum += (triangularSum(rootN) - triV) * (rootN - splitV);
  if (splitV == rootN) {
    return totalSum - triangularSum(bigN);
  }

  uint64_t curX = rootN;
  uint64_t curY = bigN / curX + 1ULL;
  int stackTop = 0;
  hullStack[stackTop++] = {0ULL, 1ULL};
  hullStack[stackTop++] = {1ULL, 0ULL};
  Unsigned128 stripSum = 0;

  while (curX > splitV) {
    uint64_t leftDx = hullStack[stackTop - 1].dx;
    uint64_t leftDy = hullStack[stackTop - 1].dy;
    if (curX <= leftDx || !aboveHyperbola(curX - leftDx, curY + leftDy, bigN)) {
      uint64_t rightDx = leftDx;
      uint64_t rightDy = leftDy;
      stackTop -= 1;
      while (stackTop > 0) {
        StepVector topVec = hullStack[stackTop - 1];
        if (curX > topVec.dx && aboveHyperbola(curX - topVec.dx, curY + topVec.dy, bigN)) {
          break;
        }
        rightDx = topVec.dx;
        rightDy = topVec.dy;
        stackTop -= 1;
      }
      leftDx = hullStack[stackTop - 1].dx;
      leftDy = hullStack[stackTop - 1].dy;
      while (true) {
        uint64_t midDx = leftDx + rightDx;
        uint64_t midDy = leftDy + rightDy;
        if (curX > midDx && aboveHyperbola(curX - midDx, curY + midDy, bigN)) {
          hullStack[stackTop++] = {midDx, midDy};
          leftDx = midDx;
          leftDy = midDy;
        } else {
          if (curX <= rightDx) {
            break;
          }
          uint64_t basePx = curX - rightDx;
          uint64_t basePy = curY + rightDy;
          if (leftDx == 0ULL) {
            uint64_t lowStep = bigN / basePx - basePy + 1ULL;
            if (lowStep < 1ULL) {
              lowStep = 1ULL;
            }
            rightDy += lowStep - 1ULL;
            uint64_t nextDx = leftDx + rightDx;
            uint64_t nextDy = leftDy + rightDy;
            hullStack[stackTop++] = {nextDx, nextDy};
            leftDx = nextDx;
            leftDy = nextDy;
            continue;
          }
          Unsigned128 lhsVal = static_cast<Unsigned128>(basePx) * leftDy;
          Unsigned128 twoProd = (static_cast<Unsigned128>(leftDx) * leftDy) << 1;
          Unsigned128 rhsBase = static_cast<Unsigned128>(basePy) * leftDx;
          if (lhsVal <= rhsBase + twoProd) {
            break;
          }
          uint64_t peakEst = static_cast<uint64_t>(
              static_cast<long double>(lhsVal - rhsBase) / static_cast<long double>(twoProd));
          bool peakFound = false;
          uint64_t candSteps[2] = {peakEst, peakEst + 1ULL};
          for (uint64_t candStep : candSteps) {
            if (candStep >= 1ULL) {
              uint64_t subPx = candStep * leftDx;
              if (basePx > subPx && aboveHyperbola(basePx - subPx, basePy + candStep * leftDy, bigN)) {
                peakFound = true;
                break;
              }
            }
          }
          if (!peakFound) {
            break;
          }
          uint64_t lowStep = 1ULL;
          uint64_t highStep = peakEst + 1ULL;
          uint64_t subPeak = peakEst * leftDx;
          if (basePx > subPeak && aboveHyperbola(basePx - subPeak, basePy + peakEst * leftDy, bigN)) {
            highStep = peakEst;
          }
          while (lowStep < highStep) {
            uint64_t midStep = (lowStep + highStep) >> 1;
            uint64_t subMid = midStep * leftDx;
            if (basePx > subMid && aboveHyperbola(basePx - subMid, basePy + midStep * leftDy, bigN)) {
              highStep = midStep;
            } else {
              lowStep = midStep + 1ULL;
            }
          }
          rightDx += (lowStep - 1ULL) * leftDx;
          rightDy += (lowStep - 1ULL) * leftDy;
          uint64_t nextDx = leftDx + rightDx;
          uint64_t nextDy = leftDy + rightDy;
          hullStack[stackTop++] = {nextDx, nextDy};
          leftDx = nextDx;
          leftDy = nextDy;
        }
      }
    }

    uint64_t maxRepeats = (curX - splitV + leftDx - 1ULL) / leftDx;
    uint64_t repeatCount = 1ULL;
    if (maxRepeats > 1ULL && curX > 2ULL * leftDx && aboveHyperbola(curX - 2ULL * leftDx, curY + 2ULL * leftDy, bigN)) {
      uint64_t highRepeats = 2ULL;
      while (highRepeats < maxRepeats) {
        uint64_t nextRepeats = std::min(maxRepeats, highRepeats << 1);
        if (curX > nextRepeats * leftDx && aboveHyperbola(curX - nextRepeats * leftDx, curY + nextRepeats * leftDy, bigN)) {
          repeatCount = nextRepeats;
          highRepeats = nextRepeats << 1;
        } else {
          highRepeats = nextRepeats - 1ULL;
          break;
        }
      }
      if (highRepeats > maxRepeats) {
        highRepeats = maxRepeats;
      }
      while (repeatCount < highRepeats) {
        uint64_t midRepeats = (repeatCount + highRepeats + 1ULL) >> 1;
        uint64_t stepX = midRepeats * leftDx;
        if (curX > stepX && aboveHyperbola(curX - stepX, curY + midRepeats * leftDy, bigN)) {
          repeatCount = midRepeats;
        } else {
          highRepeats = midRepeats - 1ULL;
        }
      }
    }

    uint64_t segLen = std::min(repeatCount * leftDx, curX - splitV);
    if (segLen > 0ULL) {
      FloorSums sums;
      if (segLen == 1ULL) {
        sums = {0, 0, 0};
      } else if (leftDx == 1ULL) {
        uint64_t linSum = (segLen * (segLen - 1ULL)) >> 1;
        uint64_t doubleMinusOne = 2ULL * segLen - 1ULL;
        Unsigned128 sqSum = (linSum % 3ULL == 0ULL) ? static_cast<Unsigned128>(linSum / 3ULL) * doubleMinusOne
                                                    : static_cast<Unsigned128>(linSum) * (doubleMinusOne / 3ULL);
        sums = {static_cast<Unsigned128>(leftDy) * linSum, sqSum * leftDy,
                sqSum * (static_cast<Unsigned128>(leftDy) * leftDy)};
      } else {
        sums = floorSumTriple(segLen, leftDy, 0ULL, leftDx);
      }
      uint64_t linSeg = (segLen * (segLen - 1ULL)) >> 1;
      uint64_t hitCount = (segLen - 1ULL) / leftDx + 1ULL;
      uint64_t hitLin = (hitCount * (hitCount - 1ULL)) >> 1;
      Unsigned128 adjustX = static_cast<Unsigned128>(hitCount) * curX - static_cast<Unsigned128>(leftDx) * hitLin;
      Unsigned128 adjustTri = static_cast<Unsigned128>(hitCount) * curY + static_cast<Unsigned128>(leftDy) * hitLin;
      Unsigned128 sumY = static_cast<Unsigned128>(segLen) * curY + sums.sumZero;
      Unsigned128 sumXY = sumY * curX - (static_cast<Unsigned128>(curY) * linSeg + sums.sumOne) - adjustX;
      Unsigned128 sumY2 = static_cast<Unsigned128>(curY) * curY * segLen + ((sums.sumZero * curY) << 1) + sums.sumTwo;
      Unsigned128 sumTri = ((sumY2 + sumY) >> 1) - adjustTri;
      stripSum += sumXY + sumTri;
    }
    curX -= repeatCount * leftDx;
    curY += repeatCount * leftDy;
  }

  uint64_t stripWidth = rootN - splitV;
  Unsigned128 sumX = triangularSum(rootN) - triangularSum(splitV);
  stripSum -= sumX * rootN + triangularSum(rootN) * stripWidth;
  return totalSum + stripSum - triangularSum(bigN);
}

static std::vector<uint64_t> buildSmallPrefix() {
  std::vector<uint64_t> prefix(static_cast<size_t>(sieveLimit + 1ULL), 0ULL);
  uint64_t halfLimit = sieveLimit >> 1;
  for (uint64_t divisor = 1ULL; divisor <= halfLimit; ++divisor) {
    for (uint64_t multiple = divisor + divisor; multiple <= sieveLimit; multiple += divisor) {
      prefix[static_cast<size_t>(multiple)] += divisor;
    }
  }
  for (uint64_t idx = 2ULL; idx <= sieveLimit; ++idx) {
    prefix[static_cast<size_t>(idx)] += prefix[static_cast<size_t>(idx - 1ULL)];
  }
  return prefix;
}

static std::string readAllInput() {
  std::string inputData;
  char chunk[1 << 16];
  while (true) {
    size_t gotBytes = std::fread(chunk, 1, sizeof(chunk), stdin);
    if (gotBytes == 0) {
      break;
    }
    inputData.append(chunk, gotBytes);
  }
  return inputData;
}

static inline uint64_t nextUnsigned(const std::string &data, size_t &pos) {
  const char *rawPtr = data.data();
  size_t totalLen = data.size();
  while (pos < totalLen && (rawPtr[pos] < '0' || rawPtr[pos] > '9')) {
    pos += 1;
  }
  uint64_t value = 0ULL;
  while (pos < totalLen && rawPtr[pos] >= '0' && rawPtr[pos] <= '9') {
    value = value * 10ULL + static_cast<uint64_t>(rawPtr[pos] - '0');
    pos += 1;
  }
  return value;
}

static void appendU128(std::string &buffer, Unsigned128 value) {
  if (value == 0) {
    buffer.push_back('0');
    buffer.push_back('\n');
    return;
  }
  char digits[48];
  int digitCount = 0;
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  for (int idx = digitCount - 1; idx >= 0; --idx) {
    buffer.push_back(digits[idx]);
  }
  buffer.push_back('\n');
}

static void appendU64(std::string &buffer, uint64_t value) {
  if (value == 0ULL) {
    buffer.push_back('0');
    buffer.push_back('\n');
    return;
  }
  char digits[24];
  int digitCount = 0;
  while (value > 0ULL) {
    digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10ULL));
    value /= 10ULL;
  }
  for (int idx = digitCount - 1; idx >= 0; --idx) {
    buffer.push_back(digits[idx]);
  }
  buffer.push_back('\n');
}

int main() {
  std::vector<uint64_t> smallPrefix = buildSmallPrefix();
  std::string inputData = readAllInput();
  size_t scanPos = 0;
  uint64_t caseCount = nextUnsigned(inputData, scanPos);
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);
  for (uint64_t caseIdx = 0ULL; caseIdx < caseCount; ++caseIdx) {
    uint64_t bigN = nextUnsigned(inputData, scanPos);
    if (bigN <= sieveLimit) {
      appendU64(outputBuffer, smallPrefix[static_cast<size_t>(bigN)]);
    } else {
      appendU128(outputBuffer, solveLarge(bigN));
    }
    if (outputBuffer.size() >= flushBlockBytes) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
