#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>

static const int ANSWER_MOD = 1000000007;
static const int HALF_MOD = 500000004;
static const int RADIX_BITS = 16;
static const int RADIX_SIZE = 1 << RADIX_BITS;
static const int RADIX_MASK = RADIX_SIZE - 1;

struct FastInput {
  std::vector<unsigned char> buffer;
  size_t cursor = 0;

  void readAll() {
    buffer.reserve(1 << 22);
    unsigned char chunk[1 << 16];
    size_t count;
    while ((count = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
      buffer.insert(buffer.end(), chunk, chunk + count);
    }
    buffer.push_back(0);
  }

  long long nextInt() {
    while (cursor < buffer.size() &&
           (buffer[cursor] < '0' || buffer[cursor] > '9') &&
           buffer[cursor] != '-') {
      ++cursor;
    }
    bool negative = false;
    if (cursor < buffer.size() && buffer[cursor] == '-') {
      negative = true;
      ++cursor;
    }
    long long value = 0;
    while (cursor < buffer.size() &&
           buffer[cursor] >= '0' && buffer[cursor] <= '9') {
      value = value * 10 + (buffer[cursor] - '0');
      ++cursor;
    }
    return negative ? -value : value;
  }
};

struct LeftEvent {
  int valueRank;
  int deltaSlope;
  int nextEvent;
  long long deltaConstant;
};

struct RightEvent {
  int valueRank;
  int groupCount;
  int sign;
  int nextEvent;
};

struct Polynomial {
  long long slope;
  long long linear;
  long long constant;
};

static void sortByDigit(const std::vector<int>& values,
                        const std::vector<int>& source,
                        std::vector<int>& target,
                        std::vector<int>& bucket,
                        int shift, int itemCount) {
  std::fill(bucket.begin(), bucket.end(), 0);
  for (int position = 0; position < itemCount; ++position) {
    int digit = (values[source[position]] >> shift) & RADIX_MASK;
    bucket[digit + 1] += 1;
  }
  for (int index = 1; index <= RADIX_SIZE; ++index) {
    bucket[index] += bucket[index - 1];
  }
  for (int position = 0; position < itemCount; ++position) {
    int item = source[position];
    int digit = (values[item] >> shift) & RADIX_MASK;
    target[bucket[digit]] = item;
    bucket[digit] += 1;
  }
}

static long long reduceMod(long long value) {
  long long remainder = value % ANSWER_MOD;
  if (remainder < 0) {
    remainder += ANSWER_MOD;
  }
  return remainder;
}

int main() {
  FastInput input;
  input.readAll();
  int elementCount = static_cast<int>(input.nextInt());
  if (elementCount <= 0) {
    fputs("0\n", stdout);
    return 0;
  }

  std::vector<int> values(elementCount);
  for (int elementIndex = 0; elementIndex < elementCount; ++elementIndex) {
    values[elementIndex] = static_cast<int>(input.nextInt());
  }

  std::vector<int> order(elementCount);
  std::vector<int> scratchOrder(elementCount);
  std::vector<int> bucket(RADIX_SIZE + 2);
  for (int position = 0; position < elementCount; ++position) {
    order[position] = position;
  }
  sortByDigit(values, order, scratchOrder, bucket, 0, elementCount);
  sortByDigit(values, scratchOrder, order, bucket, RADIX_BITS, elementCount);

  std::vector<int> ranks(elementCount);
  int uniqueCount = 0;
  int previousValue = -1;
  for (int position = 0; position < elementCount; ++position) {
    int item = order[position];
    int currentValue = values[item];
    if (currentValue != previousValue) {
      ++uniqueCount;
      previousValue = currentValue;
    }
    ranks[item] = uniqueCount;
  }

  std::vector<int> leftHead(elementCount + 4, -1);
  std::vector<int> rightHead(elementCount + 4, -1);
  std::vector<LeftEvent> leftEvents(2 * elementCount + 2);
  std::vector<RightEvent> rightEvents(2 * elementCount + 2);
  int leftEventCount = 0;
  int rightEventCount = 0;

  auto addLeftEvent = [&](int eventTime, int valueRank, int deltaSlope,
                          long long deltaConstant) {
    if (eventTime > elementCount) {
      return;
    }
    LeftEvent& slot = leftEvents[leftEventCount];
    slot.valueRank = valueRank;
    slot.deltaSlope = deltaSlope;
    slot.deltaConstant = deltaConstant;
    slot.nextEvent = leftHead[eventTime];
    leftHead[eventTime] = leftEventCount;
    ++leftEventCount;
  };

  auto addRightEvent = [&](int eventTime, int valueRank, int groupCount,
                           int sign) {
    if (eventTime > elementCount) {
      return;
    }
    RightEvent& slot = rightEvents[rightEventCount];
    slot.valueRank = valueRank;
    slot.groupCount = groupCount;
    slot.sign = sign;
    slot.nextEvent = rightHead[eventTime];
    rightHead[eventTime] = rightEventCount;
    ++rightEventCount;
  };

  std::vector<int> stackValues(elementCount);
  std::vector<int> stackCounts(elementCount);
  std::vector<int> stackStarts(elementCount);
  int stackTop = 0;
  for (int boundary = 0; boundary < elementCount; ++boundary) {
    int currentRank = ranks[boundary];
    int groupCount = 1;
    while (stackTop > 0 && stackValues[stackTop - 1] > currentRank) {
      --stackTop;
      int oldRank = stackValues[stackTop];
      int oldCount = stackCounts[stackTop];
      int firstBoundary = stackStarts[stackTop];
      int lastBoundary = boundary - 1;
      addLeftEvent(firstBoundary + 2, oldRank, oldCount,
                   -1LL * oldCount * (firstBoundary + 1));
      addLeftEvent(lastBoundary + 2, oldRank, -oldCount,
                   1LL * oldCount * (lastBoundary + 2));
      groupCount += oldCount;
    }
    stackValues[stackTop] = currentRank;
    stackCounts[stackTop] = groupCount;
    stackStarts[stackTop] = boundary;
    ++stackTop;
  }
  while (stackTop > 0) {
    --stackTop;
    int lastBoundary = elementCount - 1;
    int firstBoundary = stackStarts[stackTop];
    addLeftEvent(firstBoundary + 2, stackValues[stackTop], stackCounts[stackTop],
                 -1LL * stackCounts[stackTop] * (firstBoundary + 1));
    addLeftEvent(lastBoundary + 2, stackValues[stackTop], -stackCounts[stackTop],
                 1LL * stackCounts[stackTop] * (lastBoundary + 2));
  }

  std::vector<int> rightValues(elementCount);
  std::vector<int> rightCounts(elementCount);
  std::vector<int> rightStarts(elementCount);
  int rightTop = 0;
  for (int position = elementCount - 1; position >= 0; --position) {
    int currentRank = ranks[position];
    int groupCount = 1;
    while (rightTop > 0 && rightValues[rightTop - 1] > currentRank) {
      --rightTop;
      int oldRank = rightValues[rightTop];
      int oldCount = rightCounts[rightTop];
      int creationIndex = rightStarts[rightTop];
      int firstStart = position + 2;
      int lastStart = creationIndex + 1;
      if (firstStart - 1 >= 1) {
        addRightEvent(firstStart - 1, oldRank, oldCount, -1);
      }
      addRightEvent(lastStart, oldRank, oldCount, 1);
      groupCount += oldCount;
    }
    rightValues[rightTop] = currentRank;
    rightCounts[rightTop] = groupCount;
    rightStarts[rightTop] = position;
    ++rightTop;
  }
  while (rightTop > 0) {
    --rightTop;
    addRightEvent(rightStarts[rightTop] + 1, rightValues[rightTop],
                  rightCounts[rightTop], 1);
  }

  int treeSize = uniqueCount + 3;
  std::vector<Polynomial> coefficientTree(treeSize + 2);
  int treeLength = static_cast<int>(coefficientTree.size());

  auto addCoefficients = [&](int valueRank, long long slopeDelta,
                             long long linearDelta, long long constantDelta) {
    for (int cursor = valueRank; cursor < treeLength; cursor += cursor & -cursor) {
      coefficientTree[cursor].slope += slopeDelta;
      coefficientTree[cursor].linear += linearDelta;
      coefficientTree[cursor].constant += constantDelta;
    }
  };

  auto updatePolynomial = [&](int valueRank, int deltaSlope,
                              long long deltaConstant, int eventTime) {
    long long slopeDelta = deltaSlope;
    if (slopeDelta < 0) {
      slopeDelta += ANSWER_MOD;
    }
    long long linearDelta = reduceMod(static_cast<long long>(deltaSlope) +
                                      2LL * deltaConstant);
    long long constantDelta =
        reduceMod(-1LL * deltaSlope * eventTime * (eventTime - 1) +
                  2LL * deltaConstant * (1 - eventTime));
    addCoefficients(valueRank, slopeDelta, linearDelta, constantDelta);
  };

  long long goodness = 0;
  for (int boundary = 1; boundary <= elementCount; ++boundary) {
    for (int leftCursor = leftHead[boundary]; leftCursor != -1;
         leftCursor = leftEvents[leftCursor].nextEvent) {
      LeftEvent& currentEvent = leftEvents[leftCursor];
      updatePolynomial(currentEvent.valueRank, currentEvent.deltaSlope,
                       currentEvent.deltaConstant, boundary);
    }
    long long timeSquared =
        (1LL * boundary * boundary) % ANSWER_MOD;
    for (int rightCursor = rightHead[boundary]; rightCursor != -1;
         rightCursor = rightEvents[rightCursor].nextEvent) {
      RightEvent& currentEvent = rightEvents[rightCursor];
      long long slope = 0;
      long long linear = 0;
      long long constant = 0;
      for (int cursor = currentEvent.valueRank; cursor > 0;
           cursor -= cursor & -cursor) {
        slope += coefficientTree[cursor].slope;
        linear += coefficientTree[cursor].linear;
        constant += coefficientTree[cursor].constant;
      }
      slope = reduceMod(slope);
      linear = reduceMod(linear);
      constant = reduceMod(constant);
      long long prefixTotal =
          (slope * timeSquared + linear * boundary + constant) % ANSWER_MOD;
      long long weight = reduceMod(1LL * currentEvent.groupCount *
                                   currentEvent.sign * HALF_MOD);
      goodness = (goodness + weight * prefixTotal) % ANSWER_MOD;
    }
  }

  printf("%lld\n", goodness);
  return 0;
}
