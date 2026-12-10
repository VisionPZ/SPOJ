#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <vector>

struct BucketRange {
  uint64_t minDiameter;
  uint64_t maxDiameter;
};

static uint64_t multiplyMod(uint64_t firstFactor, uint64_t secondFactor, uint64_t modulusValue) {
  return static_cast<uint64_t>((static_cast<unsigned __int128>(firstFactor) * secondFactor) % modulusValue);
}

static uint64_t advanceGenerator(uint64_t startValue, uint64_t factorValue, uint64_t offsetValue,
                                 uint64_t modulusValue, uint64_t stepCount) {
  uint64_t combinedFactor = 1 % modulusValue;
  uint64_t combinedOffset = 0;
  uint64_t powerFactor = factorValue;
  uint64_t powerOffset = offsetValue;
  uint64_t remainingSteps = stepCount;
  while (remainingSteps > 0) {
    if ((remainingSteps & 1ULL) != 0ULL) {
      combinedFactor = multiplyMod(combinedFactor, powerFactor, modulusValue);
      combinedOffset = (multiplyMod(combinedOffset, powerFactor, modulusValue) + powerOffset) % modulusValue;
    }
    powerOffset = (multiplyMod(powerOffset, powerFactor, modulusValue) + powerOffset) % modulusValue;
    powerFactor = multiplyMod(powerFactor, powerFactor, modulusValue);
    remainingSteps >>= 1;
  }
  return (multiplyMod(startValue, combinedFactor, modulusValue) + combinedOffset) % modulusValue;
}

static uint64_t readUnsigned() {
  int ch = std::getchar();
  while (ch != EOF && (ch < '0' || ch > '9')) {
    ch = std::getchar();
  }
  uint64_t value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10ULL + static_cast<uint64_t>(ch - '0');
    ch = std::getchar();
  }
  return value;
}

int main() {
  uint64_t flowerCount = readUnsigned();
  uint64_t rawFactor = readUnsigned();
  uint64_t rawOffset = readUnsigned();
  uint64_t modulusValue = readUnsigned();
  uint64_t rawStart = readUnsigned();

  if (flowerCount <= 1ULL) {
    std::printf("0\n");
    return 0;
  }

  uint64_t factorValue = rawFactor % modulusValue;
  uint64_t offsetValue = rawOffset % modulusValue;
  uint64_t firstGenerated = (multiplyMod(factorValue, rawStart % modulusValue, modulusValue) + offsetValue) % modulusValue;
  uint64_t generatedCount = flowerCount - 1ULL;
  long double factorRatio = static_cast<long double>(factorValue) / static_cast<long double>(modulusValue);
  int64_t signedModulus = static_cast<int64_t>(modulusValue);

  auto nextDiameter = [&](uint64_t currentValue) __attribute__((always_inline)) -> uint64_t {
    uint64_t quotient = static_cast<uint64_t>(static_cast<long double>(currentValue) * factorRatio);
    int64_t remainder = static_cast<int64_t>(factorValue * currentValue + offsetValue - quotient * modulusValue);
    if (remainder < 0) {
      remainder += signedModulus;
    } else if (remainder >= signedModulus) {
      remainder -= signedModulus;
      if (remainder >= signedModulus) {
        remainder -= signedModulus;
      }
    }
    return static_cast<uint64_t>(remainder);
  };

  uint64_t chunkSize = generatedCount / 4ULL;
  uint64_t seed0 = firstGenerated;
  uint64_t seed1 = chunkSize > 0 ? advanceGenerator(seed0, factorValue, offsetValue, modulusValue, chunkSize) : seed0;
  uint64_t seed2 = chunkSize > 0 ? advanceGenerator(seed1, factorValue, offsetValue, modulusValue, chunkSize) : seed0;
  uint64_t seed3 = chunkSize > 0 ? advanceGenerator(seed2, factorValue, offsetValue, modulusValue, chunkSize) : seed0;

  uint64_t smallestDiameter = rawStart;
  uint64_t largestDiameter = rawStart;

  if (chunkSize >= 4ULL) {
    uint64_t stream0 = seed0, stream1 = seed1, stream2 = seed2, stream3 = seed3;
    uint64_t min0 = stream0, max0 = stream0;
    uint64_t min1 = stream1, max1 = stream1;
    uint64_t min2 = stream2, max2 = stream2;
    uint64_t min3 = stream3, max3 = stream3;
    for (uint64_t stepIndex = 1; stepIndex < chunkSize; ++stepIndex) {
      stream0 = nextDiameter(stream0);
      if (stream0 < min0) min0 = stream0;
      if (stream0 > max0) max0 = stream0;
      stream1 = nextDiameter(stream1);
      if (stream1 < min1) min1 = stream1;
      if (stream1 > max1) max1 = stream1;
      stream2 = nextDiameter(stream2);
      if (stream2 < min2) min2 = stream2;
      if (stream2 > max2) max2 = stream2;
      stream3 = nextDiameter(stream3);
      if (stream3 < min3) min3 = stream3;
      if (stream3 > max3) max3 = stream3;
    }
    smallestDiameter = std::min(smallestDiameter, std::min(std::min(min0, min1), std::min(min2, min3)));
    largestDiameter = std::max(largestDiameter, std::max(std::max(max0, max1), std::max(max2, max3)));
    for (uint64_t stepIndex = chunkSize * 4ULL; stepIndex < generatedCount; ++stepIndex) {
      stream3 = nextDiameter(stream3);
      if (stream3 < smallestDiameter) smallestDiameter = stream3;
      if (stream3 > largestDiameter) largestDiameter = stream3;
    }
  } else {
    uint64_t currentValue = firstGenerated;
    if (currentValue < smallestDiameter) smallestDiameter = currentValue;
    if (currentValue > largestDiameter) largestDiameter = currentValue;
    for (uint64_t stepIndex = 1; stepIndex < generatedCount; ++stepIndex) {
      currentValue = nextDiameter(currentValue);
      if (currentValue < smallestDiameter) smallestDiameter = currentValue;
      if (currentValue > largestDiameter) largestDiameter = currentValue;
    }
  }

  uint64_t diameterSpan = largestDiameter - smallestDiameter;
  if (diameterSpan == 0ULL) {
    std::printf("0\n");
    return 0;
  }

  uint64_t largestGap = 0ULL;
  if (diameterSpan <= flowerCount - 1ULL) {
    std::vector<uint8_t> presentFlags(static_cast<size_t>(diameterSpan + 1ULL), 0);
    presentFlags[static_cast<size_t>(rawStart - smallestDiameter)] = 1;
    uint64_t currentValue = firstGenerated;
    presentFlags[static_cast<size_t>(currentValue - smallestDiameter)] = 1;
    for (uint64_t stepIndex = 1; stepIndex < generatedCount; ++stepIndex) {
      currentValue = nextDiameter(currentValue);
      presentFlags[static_cast<size_t>(currentValue - smallestDiameter)] = 1;
    }
    uint64_t previousOffset = 0ULL;
    for (uint64_t offsetIndex = 1; offsetIndex <= diameterSpan; ++offsetIndex) {
      if (presentFlags[static_cast<size_t>(offsetIndex)] != 0) {
        uint64_t currentGap = offsetIndex - previousOffset;
        if (currentGap > largestGap) largestGap = currentGap;
        previousOffset = offsetIndex;
      }
    }
  } else {
    uint64_t bucketScale = static_cast<uint64_t>(
        ((static_cast<unsigned __int128>(flowerCount - 1ULL) << 64) + diameterSpan - 1ULL) / diameterSpan);
    std::vector<BucketRange> buckets(static_cast<size_t>(flowerCount), {UINT64_MAX, 0ULL});
    constexpr int prefetchDepth = 32;
    uint64_t pendingValues[prefetchDepth];
    uint64_t pendingIndices[prefetchDepth];
    for (int slotIndex = 0; slotIndex < prefetchDepth; ++slotIndex) {
      pendingValues[slotIndex] = smallestDiameter;
      pendingIndices[slotIndex] = 0ULL;
    }
    int ringHead = 0;
    auto recordDiameter = [&](uint64_t value) __attribute__((always_inline)) {
      uint64_t bucketIndex = static_cast<uint64_t>(
          (static_cast<unsigned __int128>(value - smallestDiameter) * bucketScale) >> 64);
      __builtin_prefetch(&buckets[static_cast<size_t>(bucketIndex)], 1, 0);
      uint64_t readyValue = pendingValues[ringHead];
      uint64_t readyIndex = pendingIndices[ringHead];
      pendingValues[ringHead] = value;
      pendingIndices[ringHead] = bucketIndex;
      ringHead = (ringHead + 1) & (prefetchDepth - 1);
      BucketRange &targetBucket = buckets[static_cast<size_t>(readyIndex)];
      if (readyValue < targetBucket.minDiameter) targetBucket.minDiameter = readyValue;
      if (readyValue > targetBucket.maxDiameter) targetBucket.maxDiameter = readyValue;
    };

    recordDiameter(rawStart);
    if (chunkSize >= 4ULL) {
      uint64_t stream0 = seed0, stream1 = seed1, stream2 = seed2, stream3 = seed3;
      recordDiameter(stream0);
      recordDiameter(stream1);
      recordDiameter(stream2);
      recordDiameter(stream3);
      for (uint64_t stepIndex = 1; stepIndex < chunkSize; ++stepIndex) {
        stream0 = nextDiameter(stream0);
        recordDiameter(stream0);
        stream1 = nextDiameter(stream1);
        recordDiameter(stream1);
        stream2 = nextDiameter(stream2);
        recordDiameter(stream2);
        stream3 = nextDiameter(stream3);
        recordDiameter(stream3);
      }
      for (uint64_t stepIndex = chunkSize * 4ULL; stepIndex < generatedCount; ++stepIndex) {
        stream3 = nextDiameter(stream3);
        recordDiameter(stream3);
      }
    } else {
      uint64_t currentValue = firstGenerated;
      recordDiameter(currentValue);
      for (uint64_t stepIndex = 1; stepIndex < generatedCount; ++stepIndex) {
        currentValue = nextDiameter(currentValue);
        recordDiameter(currentValue);
      }
    }

    for (int slotIndex = 0; slotIndex < prefetchDepth; ++slotIndex) {
      BucketRange &targetBucket = buckets[static_cast<size_t>(pendingIndices[slotIndex])];
      if (pendingValues[slotIndex] < targetBucket.minDiameter) {
        targetBucket.minDiameter = pendingValues[slotIndex];
      }
      if (pendingValues[slotIndex] > targetBucket.maxDiameter) {
        targetBucket.maxDiameter = pendingValues[slotIndex];
      }
    }

    uint64_t previousMaximum = smallestDiameter;
    bool havePreviousBucket = false;
    for (uint64_t bucketIndex = 0; bucketIndex < flowerCount; ++bucketIndex) {
      const BucketRange &currentBucket = buckets[static_cast<size_t>(bucketIndex)];
      if (currentBucket.minDiameter <= currentBucket.maxDiameter) {
        if (havePreviousBucket) {
          uint64_t currentGap = currentBucket.minDiameter - previousMaximum;
          if (currentGap > largestGap) largestGap = currentGap;
        }
        previousMaximum = currentBucket.maxDiameter;
        havePreviousBucket = true;
      }
    }
  }

  std::printf("%llu\n", static_cast<unsigned long long>(largestGap));
  return 0;
}
