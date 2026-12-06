# ADAHLIA — Ada and Dahlia (SPOJ)

<https://www.spoj.com/problems/ADAHLIA/>

## Problem

A generator produces flower diameters with the recurrence A[i+1] = (a*A[i] + b) mod c. Sort all N diameters and report the largest gap between neighboring values.

Input is one line with N, a, b, c and A[0]. Output one integer, the maximum sorted gap.

| item | bound |
|---|---|
| flowers N | 2 to 40000000 |
| multiplier a | 0 to 10^18 |
| offset b | 0 to 10^18 |
| modulus c | 1 to 10^18 |
| judge limit | 4000 ms, 1536 MB |

The product a*A[i] can reach 10^36, so each generator step needs exact modular reduction without slow 128-bit division.

Sample input:

```
10 2 3 31 7
```

The sample generates ten diameters from modulus 31.

Sample output:

```
8
```

The sorted diameters are 2, 2, 6, 6, 7, 7, 15, 15, 17, 17.

## Idea

Sorting forty million numbers is like sorting a whole library to find the widest shelf gap. Divide the value range into N equal buckets instead. The widest gap across buckets is at least one bucket width, so no gap inside one bucket can win. Track only the minimum and maximum value per bucket, then compare neighboring nonempty buckets. Two four-stream generator passes avoid storing all diameters, a precomputed reciprocal replaces integer division, and software prefetching hides random memory latency. Generate twice, then compare bucket edges.

## Why It Works

1. With N values spanning S, the largest sorted gap is at least ceil(S / (N - 1)).
2. Scaling each offset by `bucketScale = ceil((N - 1) * 2^64 / S)` maps any two values at least ceil(S / (N - 1)) apart into different buckets using one 128-bit multiply and a right shift.
3. The smallest value in a bucket and the largest value in the previous nonempty bucket give the exact gap between those groups.
4. Splitting the linear congruential sequence into four independent streams via fast affine exponentiation breaks the loop-carried dependency, while extended-precision quotient estimation avoids 128-bit division.

| term | meaning |
|---|---|
| `advanceGenerator` | skips K steps of the recurrence in O(log K) time to seed four parallel streams |
| `nextDiameter` | computes `(a * x + b) mod c` using `long double` quotient estimation |
| `bucketScale` | fixed-point reciprocal replacing per-element bucket division |
| `BucketRange` | packed minimum and maximum diameter for one bucket in a single cache line |

The four terms cover the parallel generator step and cache-friendly bucket layout.

A script trace of the sample:

```
generated: 7 17 6 15 2 7 17 6 15 2
sorted:    2 2 6 6 7 7 15 15 17 17
gaps:      0 4 0 1 0 8 0 2 0
diameter span: 15
max gap: 8
```

The gap from 7 to 15 is the largest, which matches the sample output.

## Code

**Helpers and input.** The affine exponentiator computes starting states for four streams, and the scanner reads five unsigned integers.

```cpp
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
```

Fast exponentiation runs in O(log N) time once before the loops.
Packing `minDiameter` and `maxDiameter` together keeps both fields in one cache line.

**First pass.** Four independent streams find the minimum and maximum diameters without 128-bit division.

```cpp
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
```

Because `modulusValue <= 10^18`, the signed residual stays within `[-c, 3c)` and needs at most two adjustments.
Four streams let the CPU overlap floating-point and integer latencies across independent chains.

**Second pass.** A prefetch ring buffer fills the bucket array, then one linear scan reads the maximum gap.

```cpp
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
```

Each diameter waits 32 steps in the ring buffer while its target bucket loads from memory.
When `diameterSpan <= flowerCount - 1`, a compact byte presence array replaces the bucket array.

## Complexity

Two linear passes replace sorting and full storage of the sequence.

| phase | time | space |
|---|---|---|
| stream setup | O(log N) | constant |
| first pass | N generator steps | constant |
| second pass | N bucket updates | one bucket array of size N |
| bucket scan | N bucket checks | constant |

The bucket count never exceeds N for any input.

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(N) |

Sorting forty million values would need O(N log N) comparisons and a large value array. Buckets with four-stream generation and prefetching keep the work linear and cache-friendly.
