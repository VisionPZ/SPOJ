#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

using Wide = unsigned __int128;

static constexpr int64_t windowRadius = 500000;

static Wide parseWide(const string& inputData) {
  Wide value = 0;
  for (char ch : inputData) {
    if (ch >= '0' && ch <= '9') {
      value = value * 10 + static_cast<unsigned>(ch - '0');
    }
  }
  return value;
}

static int64_t integerSqrt(int64_t limit) {
  int64_t root = static_cast<int64_t>(sqrt(static_cast<long double>(limit)));
  while ((root + 1) * (root + 1) <= limit) {
    ++root;
  }
  while (root * root > limit) {
    --root;
  }
  return root;
}

static vector<int64_t> oddPrimesUpTo(int64_t limit) {
  vector<int64_t> primes;
  if (limit < 3) {
    return primes;
  }
  int64_t halfLimit = (limit - 1) >> 1;
  vector<uint8_t> composite(static_cast<size_t>(halfLimit + 1), 0);
  int64_t root = integerSqrt(limit);
  for (int64_t index = 1; (index << 1) + 1 <= root; ++index) {
    if (!composite[index]) {
      int64_t prime = (index << 1) + 1;
      for (int64_t multiple = (prime * prime) >> 1; multiple <= halfLimit; multiple += prime) {
        composite[multiple] = 1;
      }
    }
  }
  primes.reserve(static_cast<size_t>(limit / max(1.0, log(static_cast<double>(limit))) * 1.1));
  for (int64_t index = 1; index <= halfLimit; ++index) {
    if (!composite[index]) {
      primes.push_back((index << 1) + 1);
    }
  }
  return primes;
}

static Wide oddSquareSum(int64_t bound) {
  Wide count = static_cast<Wide>((bound + 1) >> 1);
  return count * count - 1;
}

static Wide primeSum(int64_t limit) {
  if (limit < 2) {
    return 0;
  }
  if (limit == 2) {
    return 2;
  }
  int64_t root = integerSqrt(limit);
  int64_t halfRoot = (root - 1) >> 1;
  vector<int64_t> primes = oddPrimesUpTo(root);

  vector<uint64_t> smallSum(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    uint64_t count = static_cast<uint64_t>(index + 1);
    smallSum[index] = count * count - 1;
  }

  vector<Wide> largeSum(static_cast<size_t>(halfRoot + 1));
  vector<double> invDivisor(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    int64_t divisor = (index << 1) + 1;
    largeSum[index] = oddSquareSum(limit / divisor);
    invDivisor[index] = 1.0 / static_cast<double>(divisor);
  }

  vector<uint8_t> skipped(static_cast<size_t>(halfRoot + 1), 0);
  vector<int32_t> activeIndices(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    activeIndices[index] = static_cast<int32_t>(index);
  }
  uint64_t beforePrime = 0;
  size_t primeIndex = 0;
  for (; primeIndex < primes.size(); ++primeIndex) {
    int64_t prime = primes[primeIndex];
    int64_t square = prime * prime;
    if (square > root) {
      break;
    }
    uint64_t scaledBefore = static_cast<uint64_t>(prime) * beforePrime;
    int64_t maxDivisor = min(root, limit / square);
    int64_t maxDivisorIndex = (maxDivisor - 1) >> 1;
    int64_t splitDivisor = min(maxDivisor, root / prime);
    int64_t splitIndex = splitDivisor >= 1 ? ((splitDivisor - 1) >> 1) : -1;

    double limitOverPrime = static_cast<double>(limit / prime);
    size_t writePos = 0;
    for (size_t pos = 0; pos < activeIndices.size(); ++pos) {
      int64_t index = activeIndices[pos];
      if (skipped[index]) {
        continue;
      }
      activeIndices[writePos++] = static_cast<int32_t>(index);
      if (index <= splitIndex) {
        int64_t divisor = (index << 1) + 1;
        int64_t nextIndex = (divisor * prime) >> 1;
        largeSum[index] -= static_cast<Wide>(prime) * (largeSum[nextIndex] - beforePrime);
      } else if (index <= maxDivisorIndex) {
        int64_t quotient = static_cast<int64_t>(limitOverPrime * invDivisor[index] + 1e-9);
        uint64_t quotientSum = smallSum[(quotient - 1) >> 1];
        largeSum[index] -= static_cast<uint64_t>(prime) * quotientSum - scaledBefore;
      }
    }
    activeIndices.resize(writePos);

    for (int64_t multiple = prime >> 1; multiple <= halfRoot; multiple += prime) {
      skipped[multiple] = 1;
    }

    int64_t minIndex = square >> 1;
    int64_t maxOdd = (halfRoot << 1) + 1;
    int64_t topM = ((maxOdd / prime) - 1) >> 1;
    int64_t minM = prime >> 1;
    for (int64_t m = topM; m >= minM; --m) {
      uint64_t delta = static_cast<uint64_t>(prime) * (smallSum[m] - beforePrime);
      int64_t lo = max(minIndex, ((2 * m + 1) * prime) >> 1);
      int64_t hi = min(halfRoot, ((2 * m + 3) * prime - 2) >> 1);
      for (int64_t index = lo; index <= hi; ++index) {
        smallSum[index] -= delta;
      }
    }
    beforePrime += static_cast<uint64_t>(prime);
  }

  for (; primeIndex < primes.size(); ++primeIndex) {
    int64_t prime = primes[primeIndex];
    uint64_t scaledBefore = static_cast<uint64_t>(prime) * beforePrime;
    largeSum[0] -= static_cast<Wide>(prime) * (largeSum[prime >> 1] - beforePrime);
    int64_t maxDivisor = limit / (prime * prime);
    if (maxDivisor >= prime) {
      double limitOverPrime = static_cast<double>(limit / prime);
      for (size_t qIndex = primeIndex; qIndex < primes.size(); ++qIndex) {
        int64_t secondPrime = primes[qIndex];
        if (secondPrime > maxDivisor) {
          break;
        }
        int64_t divisorIndex = secondPrime >> 1;
        int64_t quotient = static_cast<int64_t>(limitOverPrime * invDivisor[divisorIndex] + 1e-9);
        uint64_t quotientSum = smallSum[(quotient - 1) >> 1];
        largeSum[divisorIndex] -= static_cast<uint64_t>(prime) * quotientSum - scaledBefore;
      }
    }
    beforePrime += static_cast<uint64_t>(prime);
  }

  return largeSum[0] + 2;
}

static long double liApproximation(long double value) {
  long double logarithm = log(value);
  long double denominator = 2.0L * logarithm;
  long double power = 1.0L;
  long double total = 1.0L;
  long double factorial = 1.0L;
  for (int order = 1; order <= 14; ++order) {
    factorial *= static_cast<long double>(order);
    power /= denominator;
    total += factorial * power;
  }
  return value * value / denominator * total;
}

static int64_t estimateRoot(long double target) {
  long double guess = sqrt(2.0L * target * log(max(target, 2.0L)));
  for (int iteration = 0; iteration < 10; ++iteration) {
    long double safeGuess = max(guess, 2.0L);
    guess = safeGuess - (liApproximation(safeGuess) - target) * log(safeGuess) / safeGuess;
    if (guess < 2.0L) {
      guess = 2.0L;
    }
  }
  return static_cast<int64_t>(guess);
}

static vector<int64_t> nearbyPrimes(int64_t center) {
  int64_t low = max<int64_t>(2, center - windowRadius);
  int64_t high = center + windowRadius;
  vector<int64_t> primes;
  if (low <= 2 && 2 <= high) {
    primes.push_back(2);
  }
  int64_t oddLow = (low <= 3) ? 3 : (low | 1);
  if (oddLow > high) {
    return primes;
  }
  int64_t oddCount = ((high - oddLow) >> 1) + 1;
  vector<uint8_t> composite(static_cast<size_t>(oddCount), 0);
  vector<int64_t> basePrimes = oddPrimesUpTo(integerSqrt(high));
  for (int64_t prime : basePrimes) {
    int64_t square = prime * prime;
    int64_t start = ((oddLow + prime - 1) / prime) * prime;
    if (start < square) {
      start = square;
    }
    if ((start & 1) == 0) {
      start += prime;
    }
    for (int64_t multiple = start; multiple <= high; multiple += prime << 1) {
      composite[(multiple - oddLow) >> 1] = 1;
    }
  }
  for (int64_t index = 0; index < oddCount; ++index) {
    if (!composite[index]) {
      primes.push_back(oddLow + (index << 1));
    }
  }
  return primes;
}

static int64_t searchWindow(int64_t center, Wide startingSum, Wide targetSum) {
  vector<int64_t> localPrimes = nearbyPrimes(center);
  int anchor = -1;
  for (int index = 0; index < static_cast<int>(localPrimes.size()); ++index) {
    if (localPrimes[index] <= center) {
      anchor = index;
    }
  }
  if (anchor < 0) {
    return 0;
  }
  if (startingSum == targetSum) {
    return localPrimes[anchor];
  }
  if (startingSum < targetSum) {
    Wide runningSum = startingSum;
    for (int upward = anchor + 1; upward < static_cast<int>(localPrimes.size()); ++upward) {
      runningSum += static_cast<Wide>(localPrimes[upward]);
      if (runningSum == targetSum) {
        return localPrimes[upward];
      }
      if (runningSum > targetSum) {
        break;
      }
    }
  } else {
    Wide runningSum = startingSum;
    for (int downward = anchor - 1; downward >= 0; --downward) {
      runningSum -= static_cast<Wide>(localPrimes[downward + 1]);
      if (runningSum == targetSum) {
        return localPrimes[downward];
      }
      if (runningSum < targetSum) {
        break;
      }
    }
  }
  return 0;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);

  string inputData;
  if (!(cin >> inputData)) {
    return 0;
  }
  Wide targetSum = parseWide(inputData);
  long double targetFloat = static_cast<long double>(targetSum);
  int64_t candidate = max<int64_t>(2, estimateRoot(targetFloat));
  Wide sumAtCandidate = primeSum(candidate);
  int64_t answer = searchWindow(candidate, sumAtCandidate, targetSum);

  if (answer == 0) {
    long double difference = targetFloat - static_cast<long double>(sumAtCandidate);
    long double corrected = static_cast<long double>(candidate) +
        difference * log(static_cast<long double>(candidate)) / static_cast<long double>(candidate);
    candidate = max<int64_t>(2, static_cast<int64_t>(corrected));
    sumAtCandidate = primeSum(candidate);
    answer = searchWindow(candidate, sumAtCandidate, targetSum);
  }

  if (answer == 0) {
    int64_t lower = 2;
    int64_t upper = max<int64_t>(4, candidate * 2);
    while (lower < upper) {
      int64_t middle = lower + ((upper - lower) >> 1);
      if (primeSum(middle) < targetSum) {
        lower = middle + 1;
      } else {
        upper = middle;
      }
    }
    candidate = lower;
    sumAtCandidate = primeSum(candidate);
    answer = searchWindow(candidate, sumAtCandidate, targetSum);
  }

  cout << answer << '\n';
  return 0;
}
